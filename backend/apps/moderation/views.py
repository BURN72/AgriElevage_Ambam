"""Vues de la modération (vues fines ; logique métier dans services.py)."""

from django.db.models import Count
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import SellerProfile
from apps.catalog.models import Product
from apps.common.permissions import IsAdmin

from . import services
from .models import AuditLog, Report
from .serializers import (
    AdminSellerSerializer,
    AuditLogSerializer,
    ProductModerateSerializer,
    ReportCreateSerializer,
    ReportResolveSerializer,
    ReportSerializer,
)


@extend_schema(tags=["Modération"])
class AdminSellerListView(generics.ListAPIView):
    """GET /admin/sellers/ — Vendeurs par statut (administrateur)."""

    serializer_class = AdminSellerSerializer
    permission_classes = (IsAdmin,)
    filterset_fields = ("status", "type", "locality")
    search_fields = ("business_name", "locality", "user__phone")
    ordering_fields = ("created_at", "validated_at", "business_name")
    ordering = ("-created_at",)

    def get_queryset(self):
        return SellerProfile.objects.select_related("user").annotate(
            products_count=Count("products")
        )


class _SellerActionView(APIView):
    """Point d'entrée commun à l'approbation, au rejet et à la suspension."""

    permission_classes = (IsAdmin,)
    action = ""

    def _get_profile(self) -> SellerProfile:
        from rest_framework.exceptions import NotFound

        try:
            return SellerProfile.objects.get(pk=self.kwargs["pk"])
        except SellerProfile.DoesNotExist:
            raise NotFound("Vendeur introuvable.") from None

    @extend_schema(request=None, responses={200: AdminSellerSerializer})
    def post(self, request, pk):
        profile = self._get_profile()
        service = {
            "approve": services.approve_seller,
            "reject": services.reject_seller,
            "suspend": services.suspend_seller,
        }[self.action]
        profile = service(profile, request.user)
        return Response(AdminSellerSerializer(profile).data)


@extend_schema(tags=["Modération"])
class AdminSellerApproveView(_SellerActionView):
    """POST /admin/sellers/{id}/approve/ — Valider un vendeur."""

    action = "approve"


@extend_schema(tags=["Modération"])
class AdminSellerRejectView(_SellerActionView):
    """POST /admin/sellers/{id}/reject/ — Rejeter une demande."""

    action = "reject"


@extend_schema(tags=["Modération"])
class AdminSellerSuspendView(_SellerActionView):
    """POST /admin/sellers/{id}/suspend/ — Suspendre un vendeur (masque ses produits)."""

    action = "suspend"


@extend_schema(tags=["Modération"])
class AdminProductModerateView(APIView):
    """PATCH /admin/products/{id}/moderate/ — Masquer ou rétablir un produit."""

    permission_classes = (IsAdmin,)

    def _get_product(self) -> Product:
        from rest_framework.exceptions import NotFound

        try:
            return Product.objects.get(pk=self.kwargs["pk"])
        except Product.DoesNotExist:
            raise NotFound("Produit introuvable.") from None

    @extend_schema(request=ProductModerateSerializer, responses={200: None})
    def patch(self, request, pk):
        serializer = ProductModerateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = services.moderate_product(
            self._get_product(),
            is_hidden=serializer.validated_data["is_hidden"],
            actor=request.user,
        )
        return Response({"id": product.pk, "is_hidden": product.is_hidden})


@extend_schema(tags=["Modération"])
class ReportCreateView(generics.CreateAPIView):
    """POST /reports/ — Signaler un produit ou un vendeur (connecté)."""

    serializer_class = ReportCreateSerializer
    permission_classes = (IsAuthenticated,)

    @extend_schema(responses={201: ReportSerializer})
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        report = services.create_report(author=request.user, **serializer.validated_data)
        return Response(ReportSerializer(report).data, status=status.HTTP_201_CREATED)


@extend_schema(tags=["Modération"])
class AdminReportListView(generics.ListAPIView):
    """GET /admin/reports/ — Signalements (administrateur)."""

    serializer_class = ReportSerializer
    permission_classes = (IsAdmin,)
    queryset = Report.objects.select_related("author", "product", "seller", "resolved_by")
    filterset_fields = ("status", "target_type")
    ordering_fields = ("created_at", "status")
    ordering = ("-created_at",)


@extend_schema(tags=["Modération"])
class AdminReportResolveView(APIView):
    """POST /admin/reports/{id}/resolve/ — Clore un signalement."""

    permission_classes = (IsAdmin,)

    @extend_schema(request=ReportResolveSerializer, responses={200: ReportSerializer})
    def post(self, request, pk):
        from rest_framework.exceptions import NotFound

        try:
            report = Report.objects.get(pk=pk)
        except Report.DoesNotExist:
            raise NotFound("Signalement introuvable.") from None
        serializer = ReportResolveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        report = services.resolve_report(
            report, actor=request.user, resolution=serializer.validated_data["resolution"]
        )
        return Response(ReportSerializer(report).data)


@extend_schema(tags=["Modération"])
class AdminAuditLogView(generics.ListAPIView):
    """GET /admin/audit-log/ — Journal d'audit (administrateur)."""

    serializer_class = AuditLogSerializer
    permission_classes = (IsAdmin,)
    queryset = AuditLog.objects.select_related("actor")
    filterset_fields = ("action",)
    search_fields = ("target", "action")
    ordering_fields = ("created_at",)
    ordering = ("-created_at",)
