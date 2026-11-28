"""Constantes partagées par plusieurs applications.

Les choix sont centralisés ici pour éviter les imports circulaires entre
``accounts`` et les permissions de ``common``.
"""

from django.db import models


class Role(models.TextChoices):
    """Rôles des comptes de la plateforme."""

    BUYER = "buyer", "Acheteur"
    SELLER = "seller", "Vendeur"
    ADMIN = "admin", "Administrateur"


class SellerStatus(models.TextChoices):
    """Statut de validation d'un vendeur par un administrateur."""

    PENDING = "pending", "En attente"
    APPROVED = "approved", "Validé"
    REJECTED = "rejected", "Rejeté"
    SUSPENDED = "suspended", "Suspendu"


class SellerType(models.TextChoices):
    """Nature de l'exploitation d'un vendeur."""

    INDIVIDUAL = "individual", "Particulier"
    GIC = "gic", "GIE / GIC"
    COOPERATIVE = "cooperative", "Coopérative"
