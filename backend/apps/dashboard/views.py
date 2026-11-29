from django.http import HttpResponse
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.permissions import IsSeller

from .serializers import (
    DashboardExportSerializer,
    DashboardLowStockResponseSerializer,
    DashboardPeriodSerializer,
    DashboardSalesResponseSerializer,
    DashboardSummaryResponseSerializer,
)
from .services import (
    build_sales_export_csv,
    get_dashboard_summary,
    get_low_stock_alerts,
    get_sales_breakdown,
)


class SellerDashboardSummaryView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated, IsSeller]
    serializer_class = DashboardPeriodSerializer

    @extend_schema(
        parameters=[DashboardPeriodSerializer],
        responses=DashboardSummaryResponseSerializer,
        summary="Résumé vendeur",
        tags=["Tableau de bord"],
    )
    def get(self, request):
        serializer = self.get_serializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        period = serializer.validated_data["period"]
        return Response(get_dashboard_summary(request.user, period))


class SellerDashboardSalesView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated, IsSeller]
    serializer_class = DashboardPeriodSerializer

    @extend_schema(
        parameters=[DashboardPeriodSerializer],
        responses=DashboardSalesResponseSerializer,
        summary="Ventes par période et produit",
        tags=["Tableau de bord"],
    )
    def get(self, request):
        serializer = self.get_serializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        period = serializer.validated_data["period"]
        return Response(get_sales_breakdown(request.user, period))


class SellerDashboardLowStockView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated, IsSeller]
    serializer_class = DashboardPeriodSerializer

    @extend_schema(
        responses=DashboardLowStockResponseSerializer,
        summary="Produits à stock bas",
        tags=["Tableau de bord"],
    )
    def get(self, request):
        return Response(get_low_stock_alerts(request.user))


class SellerDashboardExportView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated, IsSeller]
    serializer_class = DashboardExportSerializer

    @extend_schema(
        parameters=[DashboardPeriodSerializer, DashboardExportSerializer],
        responses={200: OpenApiTypes.BINARY, 501: OpenApiTypes.OBJECT},
        summary="Exporter les ventes du vendeur",
        tags=["Tableau de bord"],
    )
    def get(self, request):
        period_serializer = DashboardPeriodSerializer(data=request.query_params)
        period_serializer.is_valid(raise_exception=True)
        period = period_serializer.validated_data["period"]

        export_serializer = self.get_serializer(data=request.query_params)
        export_serializer.is_valid(raise_exception=True)
        file_format = export_serializer.validated_data["file_format"]

        if file_format == "pdf":
            return Response(
                {
                    "error": {
                        "code": "not_implemented",
                        "message": "L'export PDF sera disponible dans un sprint ultérieur.",
                        "details": {},
                    }
                },
                status=501,
            )

        csv_content = build_sales_export_csv(request.user, period)
        response = HttpResponse(csv_content, content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="dashboard-{period}.csv"'
        return response
