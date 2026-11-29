from django.urls import path

from . import views

urlpatterns = [
    path(
        "seller/dashboard/summary/",
        views.SellerDashboardSummaryView.as_view(),
        name="seller-dashboard-summary",
    ),
    path(
        "seller/dashboard/sales/",
        views.SellerDashboardSalesView.as_view(),
        name="seller-dashboard-sales",
    ),
    path(
        "seller/dashboard/low-stock/",
        views.SellerDashboardLowStockView.as_view(),
        name="seller-dashboard-low-stock",
    ),
    path(
        "seller/dashboard/export/",
        views.SellerDashboardExportView.as_view(),
        name="seller-dashboard-export",
    ),
]
