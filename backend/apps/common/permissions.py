"""Shared permission classes (role and ownership checks)."""

from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.accounts.models import Role, SellerStatus


def _has_role(request, role):
    user = request.user
    return bool(user and user.is_authenticated and user.role == role)


class IsBuyer(BasePermission):
    message = "Cette action est réservée aux acheteurs."

    def has_permission(self, request, view):
        return _has_role(request, Role.BUYER)


class IsSeller(BasePermission):
    message = "Cette action est réservée aux vendeurs."

    def has_permission(self, request, view):
        return _has_role(request, Role.SELLER)


class IsAdmin(BasePermission):
    message = "Cette action est réservée aux administrateurs."

    def has_permission(self, request, view):
        return _has_role(request, Role.ADMIN)


class IsApprovedSeller(BasePermission):
    """Seller whose profile was validated by an administrator."""

    message = "Votre compte vendeur doit être validé par un administrateur."

    def has_permission(self, request, view):
        if not _has_role(request, Role.SELLER):
            return False
        profile = getattr(request.user, "seller_profile", None)
        return bool(profile and profile.status == SellerStatus.APPROVED)


class IsSellerOwnerOrReadOnly(BasePermission):
    """Read for everyone; write only for the seller who owns the object.

    The object must expose a `seller` attribute pointing to a SellerProfile.
    """

    message = "Vous ne pouvez modifier que vos propres éléments."

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        return bool(user and user.is_authenticated and obj.seller.user_id == user.id)
