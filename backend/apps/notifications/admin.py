from django.contrib import admin

from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ["user", "channel", "notification_type", "is_read", "sent_at"]
    list_filter = ["channel", "notification_type", "is_read"]
    search_fields = ["message", "user__phone", "user__first_name", "user__last_name"]
