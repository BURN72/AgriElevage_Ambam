"""Permissions par rôle (docs/03-architecture.md, section 7).

Toutes ces permissions sont testées : voir ``apps/common/tests/test_permissions.py``.
"""

from rest_framework.permissions import BasePermission

from .choices import Role


class IsAdmin(BasePermission):
    """Accès réservé aux administrateurs."""

    message = "Seul un administrateur peut effectuer cette action."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role == Role.ADMIN)


class IsSeller(BasePermission):
    """Accès réservé aux comptes de type vendeur (validé ou non)."""

    message = "Seul un vendeur peut effectuer cette action."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role == Role.SELLER)


class IsApprovedSeller(BasePermission):
    """Accès réservé aux vendeurs validés par un administrateur (règle métier 7)."""

    message = "Votre profil vendeur doit être validé par un administrateur avant cette action."

    def has_permission(self, request, view):
        user = request.user
        # ``getattr(..., None)`` évite l'exception du profil inversé absent.
        profile = getattr(user, "seller_profile", None) if user and user.is_authenticated else None
        return bool(
            user
            and user.is_authenticated
            and user.role == Role.SELLER
            and profile is not None
            and profile.is_approved
        )


class IsBuyer(BasePermission):
    """Accès réservé aux comptes de type acheteur."""

    message = "Seul un acheteur peut effectuer cette action."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role == Role.BUYER)


class IsOwner(BasePermission):
    """Écriture réservée au propriétaire de l'objet.

    L'objet est considéré comme appartenant à ``obj.user``, à ``obj.seller``
    (profil vendeur) ou à ``obj.seller.user``.
    """

    message = "Vous ne pouvez modifier que vos propres données."

    def has_object_permission(self, request, view, obj):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        owner = getattr(obj, "user", None) or getattr(obj, "seller", None)
        if owner is None:
            return False
        # ``owner`` peut être un compte ou un profil vendeur.
        return owner == request.user or getattr(owner, "user", None) == request.user
