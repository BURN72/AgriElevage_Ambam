"""Modèles de modération : signalements et journal d'audit.

Références : docs/03-architecture.md (entités Report et AuditLog), règles 7 et 10.
"""

from django.conf import settings
from django.db import models

from apps.catalog.models import Product


class Report(models.Model):
    """Signalement d'un produit ou d'un vendeur par un utilisateur connecté."""

    class Status(models.TextChoices):
        OPEN = "open", "Ouvert"
        RESOLVED = "resolved", "Clos"

    class Target(models.TextChoices):
        PRODUCT = "product", "Produit"
        SELLER = "seller", "Vendeur"

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reports",
        verbose_name="auteur",
    )
    target_type = models.CharField("cible", max_length=10, choices=Target.choices)
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="reports",
        verbose_name="produit",
    )
    seller = models.ForeignKey(
        "accounts.SellerProfile",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="reports",
        verbose_name="vendeur",
    )
    reason = models.CharField("motif", max_length=500)
    status = models.CharField("statut", max_length=10, choices=Status.choices, default=Status.OPEN)
    resolution = models.TextField("résolution", blank=True)
    resolved_at = models.DateTimeField("date de résolution", null=True, blank=True)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="resolved_reports",
        verbose_name="clos par",
    )
    created_at = models.DateTimeField("date de création", auto_now_add=True)

    class Meta:
        verbose_name = "signalement"
        verbose_name_plural = "signalements"
        ordering = ("-created_at",)
        indexes = [models.Index(fields=["status"])]

    def __str__(self) -> str:
        return f"#{self.pk} {self.get_target_type_display()} — {self.get_status_display()}"


class AuditLog(models.Model):
    """Journal d'audit des actions d'administration (règle métier 10)."""

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="audit_logs",
        verbose_name="auteur",
    )
    action = models.CharField("action", max_length=100)
    target = models.CharField("cible", max_length=255, blank=True)
    details = models.JSONField("détails", default=dict, blank=True)
    created_at = models.DateTimeField("date", auto_now_add=True)

    class Meta:
        verbose_name = "entrée du journal d'audit"
        verbose_name_plural = "journal d'audit"
        ordering = ("-created_at",)
        indexes = [models.Index(fields=["action"])]

    def __str__(self) -> str:
        return f"{self.action} — {self.target}"
