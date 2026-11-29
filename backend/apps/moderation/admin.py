from django.contrib import admin

from .models import AuditLog, Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("id", "target_type", "reason", "status", "author", "created_at")
    list_filter = ("status", "target_type")
    search_fields = ("reason", "product__name", "seller__business_name")
    autocomplete_fields = ("author",)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "action", "target", "actor")
    list_filter = ("action",)
    search_fields = ("action", "target")
    readonly_fields = ("actor", "action", "target", "details", "created_at")
