from rest_framework.permissions import BasePermission

from .models import Role


class IsSeller(BasePermission):
    """Allow only authenticated users with the seller role."""

    message = "Cette action est réservée aux vendeurs."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role == Role.SELLER)
