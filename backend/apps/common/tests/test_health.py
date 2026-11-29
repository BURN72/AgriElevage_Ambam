from unittest import mock

import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_health_ok(client):
    response = client.get(reverse("health"))
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "up"}


def test_health_database_down(client):
    with mock.patch("apps.common.views.connection") as conn:
        conn.cursor.side_effect = Exception("down")
        response = client.get(reverse("health"))
    assert response.status_code == 503
    assert response.json()["status"] == "error"


def test_health_rejects_post(client):
    assert client.post(reverse("health")).status_code == 405
