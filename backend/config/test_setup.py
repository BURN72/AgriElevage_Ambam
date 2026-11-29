import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_schema_endpoint_is_available(client):
    response = client.get(reverse("schema"))
    assert response.status_code == 200


def test_swagger_docs_are_available(client):
    response = client.get(reverse("docs"))
    assert response.status_code == 200


def test_schema_documents_catalog_routes_and_jwt(client):
    import json

    response = client.get(reverse("schema"), {"format": "json"})
    schema = json.loads(response.content)
    for path in (
        "/api/v1/categories/",
        "/api/v1/products/",
        "/api/v1/products/{id}/",
        "/api/v1/products/{id}/images/",
        "/api/v1/sellers/me/products/",
    ):
        assert path in schema["paths"]
    assert "jwtAuth" in schema["components"]["securitySchemes"]
