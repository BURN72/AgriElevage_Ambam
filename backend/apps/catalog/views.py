"""Catalog views (thin: image logic lives in services.py)."""

from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import SAFE_METHODS, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.permissions import IsApprovedSeller, IsSeller, IsSellerOwnerOrReadOnly

from . import services
from .filters import ProductFilter
from .models import Category, Product, ProductImage
from .serializers import (
    CategorySerializer,
    ProductDetailSerializer,
    ProductImageSerializer,
    ProductImageUploadSerializer,
    ProductListSerializer,
    ProductWriteSerializer,
)


def product_queryset():
    return Product.objects.select_related("category", "seller").prefetch_related("images")


class CategoryListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = CategorySerializer
    queryset = Category.objects.all()

    @extend_schema(summary="Lister les catégories", tags=["Catalogue"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class ProductListCreateView(generics.ListCreateAPIView):
    filterset_class = ProductFilter
    filter_backends = [*generics.ListCreateAPIView.filter_backends, OrderingFilter]
    ordering_fields = ["price", "created_at", "name"]
    ordering = ["-created_at", "-id"]

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [AllowAny()]
        return [IsApprovedSeller()]

    def get_queryset(self):
        return product_queryset().public()

    def get_serializer_class(self):
        return ProductWriteSerializer if self.request.method == "POST" else ProductListSerializer

    @extend_schema(
        summary="Lister les produits (recherche, filtres, tri, pagination)",
        tags=["Catalogue"],
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        request=ProductWriteSerializer,
        responses={201: ProductDetailSerializer},
        summary="Publier un produit (vendeur validé)",
        tags=["Catalogue"],
    )
    def post(self, request, *args, **kwargs):
        serializer = ProductWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.save(seller=request.user.seller_profile)
        product = product_queryset().get(pk=product.pk)
        return Response(ProductDetailSerializer(product).data, status=status.HTTP_201_CREATED)


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [AllowAny()]
        return [IsApprovedSeller(), IsSellerOwnerOrReadOnly()]

    def get_queryset(self):
        return product_queryset().visible_to(self.request.user)

    def get_serializer_class(self):
        return ProductWriteSerializer if self.request.method == "PATCH" else ProductDetailSerializer

    @extend_schema(
        summary="Détail d'un produit", responses=ProductDetailSerializer, tags=["Catalogue"]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        request=ProductWriteSerializer,
        responses=ProductDetailSerializer,
        summary="Modifier un produit (vendeur propriétaire)",
        tags=["Catalogue"],
    )
    def patch(self, request, *args, **kwargs):
        product = self.get_object()
        serializer = ProductWriteSerializer(product, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        product = product_queryset().get(pk=product.pk)
        return Response(ProductDetailSerializer(product).data)

    @extend_schema(
        responses={204: None},
        summary="Retirer un produit du catalogue (désactivation, jamais de suppression)",
        tags=["Catalogue"],
    )
    def delete(self, request, *args, **kwargs):
        product = self.get_object()
        # A product may be linked to orders: it is deactivated, never deleted.
        product.is_active = False
        product.save(update_fields=["is_active", "updated_at"])
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProductImageView(APIView):
    permission_classes = [IsApprovedSeller]
    parser_classes = [MultiPartParser, FormParser]

    def _get_product(self, request, pk):
        product = get_object_or_404(Product.objects.select_related("seller"), pk=pk)
        if product.seller.user_id != request.user.id:
            self.permission_denied(request, message=IsSellerOwnerOrReadOnly.message)
        return product

    @extend_schema(
        request={"multipart/form-data": ProductImageUploadSerializer},
        responses={201: ProductImageSerializer},
        summary="Ajouter une photo (5 Mo max, 5 photos par produit)",
        tags=["Catalogue"],
    )
    def post(self, request, pk):
        product = self._get_product(request, pk)
        serializer = ProductImageUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        image = services.add_product_image(product, serializer.validated_data["image"])
        return Response(ProductImageSerializer(image).data, status=status.HTTP_201_CREATED)

    @extend_schema(
        parameters=[OpenApiParameter("image_id", OpenApiTypes.INT, required=True)],
        responses={204: None},
        summary="Retirer une photo (paramètre image_id)",
        tags=["Catalogue"],
    )
    def delete(self, request, pk):
        product = self._get_product(request, pk)
        image_id = request.query_params.get("image_id", "")
        if not image_id.isdigit():
            raise ValidationError({"image_id": ["Indiquez la photo à retirer."]})
        image = get_object_or_404(ProductImage, pk=int(image_id), product=product)
        services.remove_product_image(image)
        return Response(status=status.HTTP_204_NO_CONTENT)


class SellerProductListView(generics.ListAPIView):
    """All products of the connected seller, whatever their state."""

    permission_classes = [IsSeller]
    serializer_class = ProductListSerializer
    filterset_class = ProductFilter

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Product.objects.none()
        return product_queryset().filter(seller__user=self.request.user)

    @extend_schema(summary="Mes produits", tags=["Catalogue"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
