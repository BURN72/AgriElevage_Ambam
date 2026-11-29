"""Vues du catalogue (vues fines ; logique métier dans services.py)."""

from django.db.models import Q
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import generics, parsers, status
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.choices import Role
from apps.common.permissions import IsApprovedSeller, IsOwner, IsSeller

from .filters import ProductFilter
from .models import Category, Product
from .serializers import (
    CategorySerializer,
    ProductDetailSerializer,
    ProductImageCreateSerializer,
    ProductImageSerializer,
    ProductListSerializer,
    ProductWriteSerializer,
)
from .services import add_product_image, deactivate_product, remove_product_image


def visible_products():
    """Produits visibles publiquement : actifs et non masqués."""
    return Product.objects.filter(is_active=True, is_hidden=False)


@extend_schema(tags=["Catalogue"])
class CategoryListView(generics.ListAPIView):
    """GET /categories/ — Lister les catégories (public)."""

    serializer_class = CategorySerializer
    permission_classes = (AllowAny,)
    queryset = Category.objects.filter(is_active=True)
    search_fields = ("name",)
    filterset_fields = ("type", "parent")
    ordering_fields = ("name",)
    ordering = ("name",)


@extend_schema(tags=["Catalogue"])
@extend_schema_view(
    get=extend_schema(summary="Lister les produits"),
    post=extend_schema(summary="Publier un produit (vendeur validé)"),
)
class ProductListCreateView(generics.ListCreateAPIView):
    """GET /products/ (public) et POST /products/ (vendeur validé) — tâches S1-04 et S1-05."""

    filterset_class = ProductFilter
    search_fields = ("name", "description", "locality")
    ordering_fields = ("price", "created_at", "name", "quantity_available")
    ordering = ("-created_at",)

    def get_queryset(self):
        return visible_products().select_related("seller", "category").prefetch_related("images")

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsApprovedSeller()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ProductWriteSerializer
        return ProductListSerializer

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user.seller_profile)


@extend_schema(tags=["Catalogue"])
class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET /products/{id}/ (public), PATCH et DELETE (propriétaire, vendeur validé)."""

    filterset_class = None
    http_method_names = ("get", "patch", "delete", "head", "options")

    def get_queryset(self):
        queryset = Product.objects.select_related("seller", "category").prefetch_related("images")
        user = self.request.user
        if user.is_authenticated and user.role == Role.SELLER:
            # Un vendeur voit aussi ses propres produits inactifs ou masqués.
            return queryset.filter(Q(seller__user=user) | Q(is_active=True, is_hidden=False))
        return visible_products()

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsApprovedSeller(), IsOwner()]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return ProductDetailSerializer
        return ProductWriteSerializer

    def perform_update(self, serializer):
        serializer.save()

    def perform_destroy(self, instance):
        # Règle métier 8 : désactivation, jamais de suppression physique.
        deactivate_product(instance)


@extend_schema(tags=["Catalogue"])
class ProductImagesView(APIView):
    """Ajouter ou retirer une photo d'un produit (propriétaire)."""

    parser_classes = (parsers.MultiPartParser, parsers.FormParser)
    permission_classes = (IsApprovedSeller,)

    def _owned_product(self) -> Product:
        try:
            product = Product.objects.get(pk=self.kwargs["pk"])
        except Product.DoesNotExist:
            raise NotFound() from None
        if product.seller.user != self.request.user:
            raise PermissionDenied("Vous ne pouvez modifier que vos propres produits.")
        return product

    @extend_schema(
        request=ProductImageCreateSerializer,
        responses={201: ProductImageSerializer},
    )
    def post(self, request, pk):
        """POST /products/{id}/images/ — ajouter une photo."""
        product = self._owned_product()
        serializer = ProductImageCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        image = add_product_image(
            product,
            serializer.validated_data["image"],
            serializer.validated_data.get("order", 0),
        )
        return Response(ProductImageSerializer(image).data, status=status.HTTP_201_CREATED)

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="image",
                type=int,
                required=True,
                description="Identifiant de la photo à retirer.",
            )
        ],
        responses={204: None},
    )
    def delete(self, request, pk):
        """DELETE /products/{id}/images/?image={image_id} — retirer une photo."""
        product = self._owned_product()
        image_id = request.query_params.get("image") or request.data.get("image")
        if not image_id:
            raise ValidationError({"image": ["Paramètre « image » obligatoire."]})
        remove_product_image(product, int(image_id))
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema(tags=["Catalogue"])
class SellerProductsView(generics.ListAPIView):
    """GET /sellers/me/products/ — Mes produits (vendeur)."""

    serializer_class = ProductListSerializer
    permission_classes = (IsSeller,)
    filterset_class = ProductFilter
    search_fields = ("name",)
    ordering_fields = ("price", "created_at", "quantity_available")
    ordering = ("-created_at",)

    def get_queryset(self):
        user = self.request.user
        profile = getattr(user, "seller_profile", None) if user.is_authenticated else None
        if profile is None:
            # Requête de génération de la documentation ou compte sans profil.
            return Product.objects.none()
        return (
            Product.objects.filter(seller=profile)
            .select_related("seller", "category")
            .prefetch_related("images")
        )
