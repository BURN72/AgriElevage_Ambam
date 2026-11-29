"""Logique métier de la modération (vues fines : toute la logique est ici)."""

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.accounts.models import SellerProfile
from apps.catalog.models import Product
from apps.common.choices import SellerStatus

from .models import AuditLog, Report


def log_action(actor, action: str, target: str = "", **details) -> AuditLog:
    """Écrit une entrée au journal d'audit (règle métier 10)."""
    return AuditLog.objects.create(actor=actor, action=action, target=target, details=details)


def _transition_seller(profile: SellerProfile, new_status: str) -> None:
    if profile.status == new_status:
        raise ValidationError(
            {"status": [f"Le vendeur est déjà « {profile.get_status_display()} »."]}
        )
    profile.status = new_status
    profile.validated_at = (
        timezone.now() if new_status == SellerStatus.APPROVED else profile.validated_at
    )
    profile.save(update_fields=["status", "validated_at"])


@transaction.atomic
def approve_seller(profile: SellerProfile, actor) -> SellerProfile:
    """Valide un vendeur (il peut alors publier, règle 7)."""
    _transition_seller(profile, SellerStatus.APPROVED)
    log_action(actor, "seller.approve", f"seller:{profile.pk}", business_name=profile.business_name)
    return profile


@transaction.atomic
def reject_seller(profile: SellerProfile, actor) -> SellerProfile:
    _transition_seller(profile, SellerStatus.REJECTED)
    log_action(actor, "seller.reject", f"seller:{profile.pk}", business_name=profile.business_name)
    return profile


@transaction.atomic
def suspend_seller(profile: SellerProfile, actor) -> SellerProfile:
    """Suspend un vendeur : ses produits restent en base mais sont masqués."""
    _transition_seller(profile, SellerStatus.SUSPENDED)
    hidden_count = Product.objects.filter(seller=profile, is_hidden=False).update(is_hidden=True)
    log_action(
        actor,
        "seller.suspend",
        f"seller:{profile.pk}",
        business_name=profile.business_name,
        hidden_products=hidden_count,
    )
    return profile


@transaction.atomic
def moderate_product(product: Product, *, is_hidden: bool, actor) -> Product:
    """Masque ou rétablit un produit (aucune suppression physique, règle 8)."""
    if product.is_hidden == is_hidden:
        raise ValidationError({"is_hidden": ["Ce produit a déjà ce statut."]})
    product.is_hidden = is_hidden
    product.save(update_fields=["is_hidden", "updated_at"])
    log_action(
        actor,
        "product.hide" if is_hidden else "product.restore",
        f"product:{product.pk}",
        product_name=product.name,
    )
    return product


@transaction.atomic
def create_report(*, author, target_type: str, reason: str, product=None, seller=None) -> Report:
    if target_type == Report.Target.PRODUCT and product is None:
        raise ValidationError({"product": ["Le produit signalé est obligatoire."]})
    if target_type == Report.Target.SELLER and seller is None:
        raise ValidationError({"seller": ["Le vendeur signalé est obligatoire."]})
    return Report.objects.create(
        author=author,
        target_type=target_type,
        product=product,
        seller=seller,
        reason=reason,
    )


@transaction.atomic
def resolve_report(report: Report, *, actor, resolution: str) -> Report:
    if report.status == Report.Status.RESOLVED:
        raise ValidationError({"status": ["Ce signalement est déjà clos."]})
    report.status = Report.Status.RESOLVED
    report.resolution = resolution
    report.resolved_by = actor
    report.resolved_at = timezone.now()
    report.save(update_fields=["status", "resolution", "resolved_by", "resolved_at"])
    log_action(actor, "report.resolve", f"report:{report.pk}", resolution=resolution)
    return report
