"""Routes de la modération (préfixe /api/v1/)."""

from django.urls import path

from .views import (
    AdminAuditLogView,
    AdminProductModerateView,
    AdminReportListView,
    AdminReportResolveView,
    AdminSellerApproveView,
    AdminSellerListView,
    AdminSellerRejectView,
    AdminSellerSuspendView,
    ReportCreateView,
)

app_name = "moderation"

urlpatterns = [
    path("admin/sellers/", AdminSellerListView.as_view(), name="admin-sellers"),
    path("admin/sellers/<int:pk>/approve/", AdminSellerApproveView.as_view(), name="approve"),
    path("admin/sellers/<int:pk>/reject/", AdminSellerRejectView.as_view(), name="reject"),
    path("admin/sellers/<int:pk>/suspend/", AdminSellerSuspendView.as_view(), name="suspend"),
    path("admin/products/<int:pk>/moderate/", AdminProductModerateView.as_view(), name="moderate"),
    path("reports/", ReportCreateView.as_view(), name="reports"),
    path("admin/reports/", AdminReportListView.as_view(), name="admin-reports"),
    path("admin/reports/<int:pk>/resolve/", AdminReportResolveView.as_view(), name="resolve"),
    path("admin/audit-log/", AdminAuditLogView.as_view(), name="audit-log"),
]
