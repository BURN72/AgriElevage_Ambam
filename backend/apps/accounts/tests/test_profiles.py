"""Tâche S1-02 : profils acheteur et vendeur."""

import pytest

from apps.common.choices import SellerStatus

from .factories import SellerProfileFactory, UserFactory

pytestmark = pytest.mark.django_db

ME_URL = "/api/v1/users/me/"
SELLER_ME_URL = "/api/v1/sellers/me/"


def test_me_requires_authentication(api_client):
    response = api_client.get(ME_URL)
    assert response.status_code == 401
    assert response.data["error"]["code"] == "authentication_failed"


def test_me_returns_profile(api_client, authenticate):
    user = UserFactory(first_name="Awa", last_name="Martin")
    authenticate(api_client, user)

    response = api_client.get(ME_URL)

    assert response.status_code == 200
    assert response.data["id"] == user.id
    assert response.data["full_name"] == "Awa Martin"
    assert response.data["phone"] == user.phone


def test_me_can_update_contact_details(api_client, authenticate):
    user = UserFactory()
    authenticate(api_client, user)

    response = api_client.patch(ME_URL, {"last_name": "Ngono"}, format="json")

    assert response.status_code == 200
    user.refresh_from_db()
    assert user.last_name == "Ngono"


def test_me_does_not_allow_role_change(api_client, authenticate):
    user = UserFactory(role="buyer")
    authenticate(api_client, user)

    response = api_client.patch(ME_URL, {"role": "admin"}, format="json")

    assert response.status_code == 200
    user.refresh_from_db()
    assert user.role == "buyer"


def test_seller_profile_requires_seller_role(api_client, authenticate):
    buyer = UserFactory(role="buyer")
    authenticate(api_client, buyer)

    response = api_client.get(SELLER_ME_URL)

    assert response.status_code == 403
    assert "vendeur" in response.data["error"]["message"].lower()


def test_seller_can_read_and_update_own_profile(api_client, authenticate):
    profile = SellerProfileFactory(business_name="Ferme Stella", locality="Ambam")
    authenticate(api_client, profile.user)

    response = api_client.get(SELLER_ME_URL)
    assert response.status_code == 200
    assert response.data["business_name"] == "Ferme Stella"

    update = api_client.patch(SELLER_ME_URL, {"locality": "Kye-Ossi"}, format="json")
    assert update.status_code == 200
    profile.refresh_from_db()
    assert profile.locality == "Kye-Ossi"


def test_seller_profile_does_not_expose_status_as_editable(api_client, authenticate):
    profile = SellerProfileFactory(status=SellerStatus.PENDING)
    authenticate(api_client, profile.user)

    response = api_client.patch(SELLER_ME_URL, {"status": "approved"}, format="json")

    assert response.status_code == 200
    profile.refresh_from_db()
    assert profile.status == SellerStatus.PENDING  # seule la validation admin change le statut


def test_seller_without_profile_gets_404(api_client, authenticate):
    user = UserFactory(role="seller")
    authenticate(api_client, user)

    response = api_client.get(SELLER_ME_URL)

    assert response.status_code == 404
    assert response.data["error"]["code"] == "not_found"


def test_public_seller_profile_only_shows_approved_sellers(api_client):
    approved = SellerProfileFactory(business_name="Ferme Validee")
    pending = SellerProfileFactory(business_name="Ferme EnAttente", status=SellerStatus.PENDING)

    ok = api_client.get(f"/api/v1/sellers/{approved.id}/")
    assert ok.status_code == 200
    assert ok.data["business_name"] == "Ferme Validee"
    assert "status" not in ok.data

    hidden = api_client.get(f"/api/v1/sellers/{pending.id}/")
    assert hidden.status_code == 404
