"""Tâche S1-01 : inscription, connexion, jetons JWT, déconnexion."""

import pytest
from django.contrib.auth import get_user_model

from apps.common.choices import Role, SellerStatus

from .factories import UserFactory

pytestmark = pytest.mark.django_db

REGISTER_URL = "/api/v1/auth/register/"
LOGIN_URL = "/api/v1/auth/login/"
REFRESH_URL = "/api/v1/auth/refresh/"
LOGOUT_URL = "/api/v1/auth/logout/"


def test_register_buyer_creates_account(api_client):
    response = api_client.post(
        REGISTER_URL,
        {
            "phone": "690000001",
            "password": "MotdePasse123!",
            "first_name": "Jean",
            "last_name": "Kouam",
            "role": "buyer",
        },
        format="json",
    )

    assert response.status_code == 201
    assert response.data["role"] == "buyer"
    user = get_user_model().objects.get(phone="+237690000001")
    assert user.check_password("MotdePasse123!")
    assert user.password != "MotdePasse123!"  # le mot de passe est haché
    assert user.role == Role.BUYER


def test_register_normalizes_phone_and_rejects_duplicate(api_client):
    payload = {
        "phone": "+237 690 000 002",
        "password": "MotdePasse123!",
        "first_name": "Jean",
        "last_name": "Kouam",
    }
    assert api_client.post(REGISTER_URL, payload, format="json").status_code == 201

    response = api_client.post(REGISTER_URL, payload, format="json")
    assert response.status_code == 400
    assert response.data["error"]["code"] == "validation_error"
    assert "phone" in response.data["error"]["details"]


@pytest.mark.parametrize("phone", ["12345", "650000000000000", "abcdefg", ""])
def test_register_rejects_invalid_phone(api_client, phone):
    response = api_client.post(
        REGISTER_URL,
        {
            "phone": phone,
            "password": "MotdePasse123!",
            "first_name": "Jean",
            "last_name": "Kouam",
        },
        format="json",
    )
    assert response.status_code == 400
    assert "phone" in response.data["error"]["details"]


def test_register_seller_requires_business_name(api_client):
    response = api_client.post(
        REGISTER_URL,
        {
            "phone": "690000003",
            "password": "MotdePasse123!",
            "first_name": "Marie",
            "last_name": "Essono",
            "role": "seller",
        },
        format="json",
    )
    assert response.status_code == 400
    assert "business_name" in response.data["error"]["details"]


def test_register_seller_creates_pending_profile(api_client):
    response = api_client.post(
        REGISTER_URL,
        {
            "phone": "690000004",
            "password": "MotdePasse123!",
            "first_name": "Marie",
            "last_name": "Essono",
            "role": "seller",
            "business_name": "Ferme Marie",
            "locality": "Ambam",
        },
        format="json",
    )

    assert response.status_code == 201
    profile = get_user_model().objects.get(phone="+237690000004").seller_profile
    assert profile.status == SellerStatus.PENDING
    assert profile.business_name == "Ferme Marie"


def test_register_rejects_weak_password(api_client):
    response = api_client.post(
        REGISTER_URL,
        {
            "phone": "690000005",
            "password": "123",
            "first_name": "Jean",
            "last_name": "Kouam",
        },
        format="json",
    )
    assert response.status_code == 400
    assert "password" in response.data["error"]["details"]


def test_login_returns_tokens_and_user(api_client):
    user = UserFactory(phone="+237690000006", password="MotdePasse123!")

    response = api_client.post(
        LOGIN_URL, {"phone": "690000006", "password": "MotdePasse123!"}, format="json"
    )

    assert response.status_code == 200
    assert "access" in response.data
    assert "refresh" in response.data
    assert response.data["user"]["id"] == user.id
    assert response.data["user"]["role"] == user.role


def test_login_with_wrong_password_is_rejected(api_client):
    UserFactory(phone="+237690000007", password="MotdePasse123!")

    response = api_client.post(
        LOGIN_URL, {"phone": "690000007", "password": "MauvaisMotDePasse"}, format="json"
    )

    assert response.status_code == 401
    assert response.data["error"]["code"] == "authentication_failed"


def test_refresh_rotates_token(api_client):
    UserFactory(phone="+237690000008", password="MotdePasse123!")
    login = api_client.post(
        LOGIN_URL, {"phone": "690000008", "password": "MotdePasse123!"}, format="json"
    )

    response = api_client.post(REFRESH_URL, {"refresh": login.data["refresh"]}, format="json")

    assert response.status_code == 200
    assert response.data["access"]


def test_logout_blacklists_refresh_token(api_client, authenticate):
    user = UserFactory(phone="+237690000009", password="MotdePasse123!")
    authenticate(api_client, user)
    login = api_client.post(
        LOGIN_URL, {"phone": "690000009", "password": "MotdePasse123!"}, format="json"
    )
    refresh = login.data["refresh"]

    logout = api_client.post(LOGOUT_URL, {"refresh": refresh}, format="json")
    assert logout.status_code == 204

    reuse = api_client.post(REFRESH_URL, {"refresh": refresh}, format="json")
    assert reuse.status_code == 401


def test_refresh_without_token_is_rejected(api_client):
    response = api_client.post(REFRESH_URL, {}, format="json")
    assert response.status_code == 400
    assert response.data["error"]["code"] == "validation_error"
