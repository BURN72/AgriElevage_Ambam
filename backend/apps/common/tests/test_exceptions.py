import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_405_uses_uniform_format(api_client):
    from apps.accounts.tests.factories import UserFactory

    api_client.force_authenticate(user=UserFactory())
<<<<<<< HEAD
    response = api_client.put(reverse("accounts:users-me"), {})
=======
    response = api_client.delete(reverse("accounts:me"))
>>>>>>> 9eead0782887389d5c6c3ca962dd8abd70c1ef79
    assert response.status_code == 405
    assert response.data["error"]["code"] == "method_not_allowed"


@pytest.mark.django_db
def test_invalid_token_uses_uniform_format(api_client):
    api_client.credentials(HTTP_AUTHORIZATION="Bearer bad.token.value")
<<<<<<< HEAD
    response = api_client.get(reverse("accounts:users-me"))
=======
    response = api_client.get(reverse("accounts:me"))
>>>>>>> 9eead0782887389d5c6c3ca962dd8abd70c1ef79
    assert response.status_code == 401
    assert set(response.data["error"]) == {"code", "message", "details"}
