"""Business logic for authentication."""

from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken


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
