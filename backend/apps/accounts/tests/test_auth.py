import pytest
from django.urls import reverse

from apps.accounts.models import Role, User
from apps.accounts.validators import normalize_phone

from .factories import UserFactory

PASSWORD = "MotDePasse123"


def register_payload(**overrides):
    data = {
        "phone": "677 12 34 56",
        "first_name": "Awa",
        "last_name": "Mbarga",
        "password": PASSWORD,
    }
    data.update(overrides)
    return data


@pytest.mark.parametrize(
    "raw",
    ["677123456", "+237677123456", "237 677 12 34 56", "00237677123456", "6.77.12.34.56"],
)
def test_normalize_phone_accepts_cameroon_formats(raw):
    assert normalize_phone(raw) == "+237677123456"


@pytest.mark.parametrize("raw", ["", "12345", "577123456", "+33612345678", "abc"])
def test_normalize_phone_rejects_invalid_numbers(raw):
    from django.core.exceptions import ValidationError

    with pytest.raises(ValidationError):
        normalize_phone(raw)


@pytest.mark.django_db
class TestRegister:
    url = "auth-register"

    def test_register_buyer_by_default(self, api_client):
        response = api_client.post(reverse(self.url), register_payload())
        assert response.status_code == 201
        assert response.data["user"]["phone"] == "+237677123456"
        assert response.data["user"]["role"] == Role.BUYER
        assert "access" in response.data and "refresh" in response.data
        assert "password" not in response.data["user"]

    def test_register_seller(self, api_client):
        response = api_client.post(reverse(self.url), register_payload(role="seller"))
        assert response.status_code == 201
        assert response.data["user"]["role"] == Role.SELLER

    def test_password_is_hashed(self, api_client):
        api_client.post(reverse(self.url), register_payload())
        user = User.objects.get(phone="+237677123456")
        assert user.password != PASSWORD
        assert user.check_password(PASSWORD)

    def test_cannot_register_as_admin(self, api_client):
        response = api_client.post(reverse(self.url), register_payload(role="admin"))
        assert response.status_code == 400
        assert response.data["error"]["code"] == "validation_error"
        assert not User.objects.filter(role=Role.ADMIN).exists()

    def test_phone_must_be_unique_even_with_other_format(self, api_client):
        UserFactory(phone="+237677123456")
        response = api_client.post(reverse(self.url), register_payload(phone="677123456"))
        assert response.status_code == 400
        assert "phone" in response.data["error"]["details"]

    def test_invalid_phone(self, api_client):
        response = api_client.post(reverse(self.url), register_payload(phone="123"))
        assert response.status_code == 400
        assert "phone" in response.data["error"]["details"]

    def test_weak_password_is_refused(self, api_client):
        response = api_client.post(reverse(self.url), register_payload(password="123"))
        assert response.status_code == 400
        assert "password" in response.data["error"]["details"]

    def test_email_is_optional(self, api_client):
        response = api_client.post(reverse(self.url), register_payload())
        assert response.data["user"]["email"] == ""

    def test_register_is_rate_limited(self, api_client):
        for i in range(10):
            api_client.post(reverse(self.url), register_payload(phone=f"6700000{i:02d}"))
        response = api_client.post(reverse(self.url), register_payload(phone="670000099"))
        assert response.status_code == 429
        assert response.data["error"]["code"] == "throttled"


@pytest.mark.django_db
class TestLogin:
    url = "auth-login"

    def test_login_success(self, api_client):
        user = UserFactory(phone="+237677123456")
        response = api_client.post(
            reverse(self.url), {"phone": "677 12 34 56", "password": PASSWORD}
        )
        assert response.status_code == 200
        assert response.data["user"]["id"] == user.id
        assert "access" in response.data and "refresh" in response.data

    def test_wrong_password(self, api_client):
        UserFactory(phone="+237677123456")
        response = api_client.post(reverse(self.url), {"phone": "677123456", "password": "x"})
        assert response.status_code == 401
        assert response.data["error"]["message"] == "Téléphone ou mot de passe incorrect."

    def test_unknown_or_malformed_phone_gives_same_message(self, api_client):
        for phone in ("690000000", "abc"):
            response = api_client.post(reverse(self.url), {"phone": phone, "password": PASSWORD})
            assert response.status_code == 401
            assert response.data["error"]["message"] == "Téléphone ou mot de passe incorrect."

    def test_inactive_user_cannot_login(self, api_client):
        UserFactory(phone="+237677123456", is_active=False)
        response = api_client.post(reverse(self.url), {"phone": "677123456", "password": PASSWORD})
        assert response.status_code == 401

    def test_login_is_rate_limited(self, api_client):
        for _ in range(10):
            api_client.post(reverse(self.url), {"phone": "677123456", "password": "x"})
        response = api_client.post(reverse(self.url), {"phone": "677123456", "password": "x"})
        assert response.status_code == 429


@pytest.mark.django_db
class TestRefreshAndLogout:
    def login(self, api_client):
        UserFactory(phone="+237677123456")
        response = api_client.post(
            reverse("auth-login"), {"phone": "677123456", "password": PASSWORD}
        )
        return response.data

    def test_refresh_returns_new_access_token(self, api_client):
        tokens = self.login(api_client)
        response = api_client.post(reverse("auth-refresh"), {"refresh": tokens["refresh"]})
        assert response.status_code == 200
        assert "access" in response.data

    def test_logout_blacklists_refresh_token(self, api_client):
        tokens = self.login(api_client)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        response = api_client.post(reverse("auth-logout"), {"refresh": tokens["refresh"]})
        assert response.status_code == 204
        api_client.credentials()
        again = api_client.post(reverse("auth-refresh"), {"refresh": tokens["refresh"]})
        assert again.status_code == 401

    def test_logout_requires_authentication(self, api_client):
        response = api_client.post(reverse("auth-logout"), {"refresh": "abc"})
        assert response.status_code == 401
        assert response.data["error"]["code"] == "not_authenticated"

    def test_logout_with_invalid_token_is_accepted(self, api_client):
        tokens = self.login(api_client)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        response = api_client.post(reverse("auth-logout"), {"refresh": "not-a-token"})
        assert response.status_code == 204

    def test_logout_requires_refresh_field(self, api_client):
        tokens = self.login(api_client)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        response = api_client.post(reverse("auth-logout"), {})
        assert response.status_code == 400


@pytest.mark.django_db
def test_create_superuser_is_admin():
    admin = User.objects.create_superuser(
        "677000001", "MotDePasse123", first_name="A", last_name="B"
    )
    assert admin.role == Role.ADMIN
    assert admin.is_staff and admin.is_superuser
