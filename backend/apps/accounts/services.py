"""Business logic for accounts and authentication."""

from django.db import transaction
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Role, SellerProfile, User


def issue_tokens(user):
    """Create a refresh/access token pair for the user."""
    refresh = RefreshToken.for_user(user)
    return {"refresh": str(refresh), "access": str(refresh.access_token)}


def blacklist_refresh_token(token):
    """Invalidate a refresh token. Return False if the token is invalid."""
    try:
        RefreshToken(token).blacklist()
    except TokenError:
        return False
    return True


def get_or_create_seller_profile(user):
    """Return the seller profile, creating a pending one if it is missing."""
    profile, _ = SellerProfile.objects.get_or_create(user=user)
    return profile


@transaction.atomic
def register_user(*, password, **fields):
    """Create a user; a seller also gets a pending profile awaiting admin approval."""
    user = User.objects.create_user(password=password, **fields)
    if user.role == Role.SELLER:
        get_or_create_seller_profile(user)
    return user
