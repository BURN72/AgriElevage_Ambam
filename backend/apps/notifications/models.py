"""Notification models (in-app and SMS)."""

from django.conf import settings
from django.db import models
from django.utils import timezone


class NotificationChannel(models.TextChoices):
    IN_APP = "in_app", "Dans l'application"
    SMS = "sms", "SMS"


class Notification(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    channel = models.CharField(
        "canal",
        max_length=10,
        choices=NotificationChannel.choices,
        default=NotificationChannel.IN_APP,
    )
    notification_type = models.CharField("type", max_length=50)
    message = models.CharField("message", max_length=255)
    details = models.JSONField("détails", default=dict, blank=True)
    is_read = models.BooleanField("lue", default=False)
    sent_at = models.DateTimeField("date d'envoi", default=timezone.now)

    class Meta:
        verbose_name = "notification"
        verbose_name_plural = "notifications"
        ordering = ["-sent_at", "-id"]
        indexes = [
            models.Index(fields=["user", "is_read", "-sent_at"]),
            models.Index(fields=["notification_type"]),
        ]

    def __str__(self) -> str:
        return f"{self.user_id}:{self.notification_type}"
