import pytest
from django.urls import reverse

from apps.accounts.models import Role, SellerProfile, SellerStatus
from apps.accounts.tests.factories import (
    SellerFactory,
    SellerProfileFactory,
    UserFactory,
)


def login_as(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.mark.django_db
class TestUserMe:
    url = "users-me"

    def test_requires_authentication(self, api_client):
        response = api_client.get(reverse(self.url))
        assert response.status_code == 401
        assert response.data["error"]["code"] == "not_authenticated"

    def test_get_own_profile(self, api_client):
        user = UserFactory(locality="Ambam")
        response = login_as(api_client, user).get(reverse(self.url))
        assert response.status_code == 200
        assert response.data["phone"] == user.phone
        assert response.data["locality"] == "Ambam"
        assert "password" not in response.data

    def test_patch_name_and_locality(self, api_client):
        user = UserFactory()
        response = login_as(api_client, user).patch(
            reverse(self.url), {"first_name": "Mireille", "locality": "Ebolowa"}
        )
        assert response.status_code == 200
        user.refresh_from_db()
        assert (user.first_name, user.locality) == ("Mireille", "Ebolowa")

    def test_patch_phone_is_normalized(self, api_client):
        user = UserFactory()
        login_as(api_client, user).patch(reverse(self.url), {"phone": "699 11 22 33"})
        user.refresh_from_db()
        assert user.phone == "+237699112233"

    def test_patch_phone_already_used_by_someone_else(self, api_client):
        UserFactory(phone="+237677000001")
        user = UserFactory()
        response = login_as(api_client, user).patch(reverse(self.url), {"phone": "677000001"})
        assert response.status_code == 400
        assert "phone" in response.data["error"]["details"]

    def test_patch_keeping_own_phone_is_allowed(self, api_client):
        user = UserFactory(phone="+237677000002")
        response = login_as(api_client, user).patch(reverse(self.url), {"phone": "677000002"})
        assert response.status_code == 200

    def test_patch_invalid_phone(self, api_client):
        response = login_as(api_client, UserFactory()).patch(reverse(self.url), {"phone": "12"})
        assert response.status_code == 400

    def test_role_cannot_be_changed(self, api_client):
        user = UserFactory()
        response = login_as(api_client, user).patch(reverse(self.url), {"role": "admin"})
        assert response.status_code == 200
        user.refresh_from_db()
        assert user.role == Role.BUYER

    def test_put_is_not_allowed(self, api_client):
        response = login_as(api_client, UserFactory()).put(reverse(self.url), {})
        assert response.status_code == 405


@pytest.mark.django_db
class TestSellerMe:
    url = "sellers-me"

    def test_requires_authentication(self, api_client):
        assert api_client.get(reverse(self.url)).status_code == 401

    def test_buyer_is_forbidden(self, api_client):
        response = login_as(api_client, UserFactory()).get(reverse(self.url))
        assert response.status_code == 403
        assert response.data["error"]["code"] == "permission_denied"

    def test_admin_is_forbidden(self, api_client):
        admin = UserFactory(role=Role.ADMIN)
        assert login_as(api_client, admin).get(reverse(self.url)).status_code == 403

    def test_profile_is_created_pending_at_registration(self, api_client):
        response = api_client.post(
            reverse("auth-register"),
            {
                "phone": "677123456",
                "first_name": "Awa",
                "last_name": "Mbarga",
                "password": "MotDePasse123",
                "role": "seller",
            },
        )
        assert response.status_code == 201
        profile = SellerProfile.objects.get(user__phone="+237677123456")
        assert profile.status == SellerStatus.PENDING

    def test_buyer_registration_creates_no_profile(self, api_client):
        api_client.post(
            reverse("auth-register"),
            {
                "phone": "677123457",
                "first_name": "Awa",
                "last_name": "Mbarga",
                "password": "MotDePasse123",
            },
        )
        assert SellerProfile.objects.count() == 0

    def test_get_creates_missing_profile(self, api_client):
        seller = SellerFactory()
        response = login_as(api_client, seller).get(reverse(self.url))
        assert response.status_code == 200
        assert response.data["status"] == SellerStatus.PENDING

    def test_seller_updates_own_profile(self, api_client):
        profile = SellerProfileFactory()
        response = login_as(api_client, profile.user).patch(
            reverse(self.url),
            {"farm_name": "GIC Les Palmiers", "seller_type": "gic", "description": "Plantain"},
        )
        assert response.status_code == 200
        profile.refresh_from_db()
        assert profile.farm_name == "GIC Les Palmiers"
        assert profile.seller_type == "gic"

    def test_seller_cannot_approve_himself(self, api_client):
        profile = SellerProfileFactory()
        response = login_as(api_client, profile.user).patch(
            reverse(self.url), {"status": "approved", "validated_at": "2026-01-01T00:00:00Z"}
        )
        assert response.status_code == 200
        profile.refresh_from_db()
        assert profile.status == SellerStatus.PENDING
        assert profile.validated_at is None

    def test_invalid_seller_type(self, api_client):
        profile = SellerProfileFactory()
        response = login_as(api_client, profile.user).patch(
            reverse(self.url), {"seller_type": "multinational"}
        )
        assert response.status_code == 400

    def test_sellers_only_see_their_own_profile(self, api_client):
        mine = SellerProfileFactory(farm_name="Ma ferme")
        SellerProfileFactory(farm_name="Autre ferme")
        response = login_as(api_client, mine.user).get(reverse(self.url))
        assert response.data["farm_name"] == "Ma ferme"


@pytest.mark.django_db
class TestSellerPublic:
    def test_approved_seller_is_public(self, api_client):
        profile = SellerProfileFactory(status=SellerStatus.APPROVED)
        response = api_client.get(reverse("sellers-detail", args=[profile.pk]))
        assert response.status_code == 200
        assert response.data["farm_name"] == "Ferme Ntoumou"

    def test_public_profile_hides_private_data(self, api_client):
        profile = SellerProfileFactory(status=SellerStatus.APPROVED)
        response = api_client.get(reverse("sellers-detail", args=[profile.pk]))
        for field in ("phone", "user", "status", "email", "validated_at"):
            assert field not in response.data

    @pytest.mark.parametrize(
        "status",
        [SellerStatus.PENDING, SellerStatus.REJECTED, SellerStatus.SUSPENDED],
    )
    def test_non_approved_seller_is_not_found(self, api_client, status):
        profile = SellerProfileFactory(status=status)
        response = api_client.get(reverse("sellers-detail", args=[profile.pk]))
        assert response.status_code == 404
        assert response.data["error"]["code"] == "not_found"

    def test_unknown_seller(self, api_client):
        assert api_client.get(reverse("sellers-detail", args=[999])).status_code == 404
