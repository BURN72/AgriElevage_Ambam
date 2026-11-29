"""Fixtures partagées de la suite de tests."""

import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User


@pytest.fixture
def api_client() -> APIClient:
    """Client de test DRF, non authentifié."""
    return APIClient()


@pytest.fixture
def authenticate():
    """Renvoie une fonction qui connecte un client DRF avec un jeton JWT valide."""

    def _authenticate(client: APIClient, user: User) -> APIClient:
        from rest_framework_simplejwt.tokens import RefreshToken

        token = RefreshToken.for_user(user).access_token
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        return client

    return _authenticate


@pytest.fixture
def client_for(authenticate):
    """Renvoie une fonction qui crée un **nouveau** client DRF connecté à l'utilisateur donné."""

    def _client_for(user: User) -> APIClient:
        return authenticate(APIClient(), user)

    return _client_for
