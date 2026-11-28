"""Logique métier du catalogue."""

from django.utils.translation import gettext as _
from rest_framework.exceptions import NotFound

from .models import Product, ProductImage


def deactivate_product(product: Product) -> None:
    """Désactive un produit.

    Règle métier 8 : un produit lié à une commande n'est jamais supprimé
    physiquement — on le désactive toujours, commande liée ou non.
    """
    product.is_active = False
    product.save(update_fields=["is_active", "updated_at"])


def add_product_image(product: Product, image, order: int = 0) -> ProductImage:
    """Ajoute une photo à un produit en respectant son ordre."""
    return ProductImage.objects.create(product=product, image=image, order=order)


def remove_product_image(product: Product, image_id: int) -> None:
    """Retire une photo d'un produit (erreur 404 si elle n'existe pas)."""
    deleted, _related = product.images.filter(pk=image_id).delete()
    if not deleted:
        raise NotFound(_("Cette photo n'existe pas."))
