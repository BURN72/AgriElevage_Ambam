import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_schema_endpoint_is_available(client):
    response = client.get(reverse("schema"))
    assert response.status_code == 200


def test_swagger_docs_are_available(client):
    response = client.get(reverse("docs"))
    assert response.status_code == 200
