"""Tâche S1-04 : CRUD des produits et respect des permissions."""

import pytest

from apps.common.choices import SellerStatus

from .factories import ProductFactory, SellerProfileFactory

pytestmark = pytest.mark.django_db

PRODUCTS_URL = "/api/v1/products/"


def _payload(**overrides):
    payload = {
        "category": None,  # renseigné par le test
        "name": "Igname d'Ambam",
        "description": "Igname fraîche de saison.",
        "price": 2500,
        "unit": "kg",
        "quantity_available": 12,
        "locality": "Ambam",
    }
    payload.update(overrides)
    return payload


def test_product_list_is_public(api_client):
    ProductFactory()
    response = api_client.get(PRODUCTS_URL)

    assert response.status_code == 200
    assert response.data["count"] >= 1
    assert "results" in response.data


def test_product_creation_requires_authentication(api_client):
    response = api_client.post(PRODUCTS_URL, _payload(), format="json")
    assert response.status_code == 401


def test_product_creation_forbidden_for_buyer(api_client, authenticate):
    from apps.accounts.tests.factories import UserFactory

    buyer = UserFactory(role="buyer")
    authenticate(api_client, buyer)
    response = api_client.post(PRODUCTS_URL, _payload(), format="json")

    assert response.status_code == 403
    assert "vendeur" in response.data["error"]["message"].lower()


def test_product_creation_forbidden_for_unapproved_seller(api_client, authenticate):
    profile = SellerProfileFactory(status=SellerStatus.PENDING)
    authenticate(api_client, profile.user)

    response = api_client.post(
        PRODUCTS_URL, _payload(category=ProductFactory().category_id), format="json"
    )

    assert response.status_code == 403
    assert response.data["error"]["code"] == "permission_denied"
    assert "validé" in response.data["error"]["message"]


def test_approved_seller_can_create_product(api_client, authenticate):
    profile = SellerProfileFactory(status=SellerStatus.APPROVED)
    category = ProductFactory().category
    authenticate(api_client, profile.user)

    response = api_client.post(PRODUCTS_URL, _payload(category=category.id), format="json")

    assert response.status_code == 201
    assert response.data["name"] == "Igname d'Ambam"
    assert profile.products.count() == 1
    product = profile.products.get()
    assert product.seller == profile
    assert product.price == 2500


def test_product_price_must_be_positive(api_client, authenticate):
    profile = SellerProfileFactory(status=SellerStatus.APPROVED)
    category = ProductFactory().category
    authenticate(api_client, profile.user)

    response = api_client.post(PRODUCTS_URL, _payload(category=category.id, price=0), format="json")

    assert response.status_code == 400
    assert response.data["error"]["code"] == "validation_error"
    assert "price" in response.data["error"]["details"]


def test_unknown_category_is_rejected(api_client, authenticate):
    profile = SellerProfileFactory(status=SellerStatus.APPROVED)
    authenticate(api_client, profile.user)

    response = api_client.post(PRODUCTS_URL, _payload(category=999999), format="json")

    assert response.status_code == 400
    assert "category" in response.data["error"]["details"]


def test_product_detail_is_public(api_client):
    product = ProductFactory(name="Poulet local")

    response = api_client.get(f"{PRODUCTS_URL}{product.id}/")

    assert response.status_code == 200
    assert response.data["name"] == "Poulet local"
    assert response.data["seller"]["business_name"] == product.seller.business_name


def test_hidden_product_is_not_public(api_client):
    product = ProductFactory(is_hidden=True)

    assert api_client.get(f"{PRODUCTS_URL}{product.id}/").status_code == 404
    assert api_client.get(PRODUCTS_URL).data["count"] == 0


def test_owner_can_update_product(api_client, authenticate):
    product = ProductFactory()
    authenticate(api_client, product.seller.user)

    response = api_client.patch(
        f"{PRODUCTS_URL}{product.id}/",
        {"price": 3000, "category": product.category_id},
        format="json",
    )

    assert response.status_code == 200
    product.refresh_from_db()
    assert product.price == 3000


def test_other_seller_cannot_update_product(api_client, authenticate):
    product = ProductFactory()
    other = SellerProfileFactory(status=SellerStatus.APPROVED)
    authenticate(api_client, other.user)

    response = api_client.patch(
        f"{PRODUCTS_URL}{product.id}/",
        {"price": 3000, "category": product.category_id},
        format="json",
    )

    assert response.status_code == 403


def test_anonymous_cannot_update_product(api_client):
    product = ProductFactory()
    response = api_client.patch(f"{PRODUCTS_URL}{product.id}/", {"price": 3000}, format="json")
    assert response.status_code == 401


def test_delete_deactivates_instead_of_removing(api_client, authenticate):
    """Règle métier 8 : jamais de suppression physique."""
    from apps.catalog.models import Product

    product = ProductFactory()
    authenticate(api_client, product.seller.user)

    response = api_client.delete(f"{PRODUCTS_URL}{product.id}/")

    assert response.status_code == 204
    product.refresh_from_db()
    assert Product.objects.filter(pk=product.pk, is_active=False).exists()

    # Inactif : plus visible publiquement, mais le vendeur le retrouve dans son espace.
    assert api_client.get(f"{PRODUCTS_URL}{product.id}/").data["is_active"] is False
    assert api_client.get(PRODUCTS_URL).data["count"] == 0


def test_seller_sees_only_own_products(api_client, authenticate):
    mine = ProductFactory(name="Mes tomates")
    ProductFactory(name="Autre produit")
    authenticate(api_client, mine.seller.user)

    response = api_client.get("/api/v1/sellers/me/products/")

    assert response.status_code == 200
    assert response.data["count"] == 1
    assert response.data["results"][0]["name"] == "Mes tomates"


def test_seller_without_profile_sees_empty_list(api_client, authenticate):
    """Un compte vendeur sans profil (cas limite) reçoit une liste vide, pas une erreur."""
    from apps.accounts.tests.factories import UserFactory
    from apps.common.choices import Role

    authenticate(api_client, UserFactory(role=Role.SELLER))

    response = api_client.get("/api/v1/sellers/me/products/")

    assert response.status_code == 200
    assert response.data["count"] == 0


# ---------------------------------------------------------------------------
# Validations du formulaire produit (S2-12 : chemins de validation serveur)
# ---------------------------------------------------------------------------
def test_product_name_must_be_long_enough(api_client, authenticate):
    profile = SellerProfileFactory(status=SellerStatus.APPROVED)
    category = ProductFactory().category
    authenticate(api_client, profile.user)

    response = api_client.post(
        PRODUCTS_URL, _payload(category=category.id, name="ab"), format="json"
    )

    assert response.status_code == 400
    assert "name" in response.data["error"]["details"]


def test_product_rejects_inactive_category(api_client, authenticate):
    from .factories import CategoryFactory

    profile = SellerProfileFactory(status=SellerStatus.APPROVED)
    category = CategoryFactory(is_active=False)
    authenticate(api_client, profile.user)

    response = api_client.post(PRODUCTS_URL, _payload(category=category.id), format="json")

    assert response.status_code == 400
    assert "category" in response.data["error"]["details"]


def test_product_rejects_past_available_until(api_client, authenticate):
    profile = SellerProfileFactory(status=SellerStatus.APPROVED)
    category = ProductFactory().category
    authenticate(api_client, profile.user)

    response = api_client.post(
        PRODUCTS_URL,
        _payload(category=category.id, available_until="2020-01-01"),
        format="json",
    )

    assert response.status_code == 400
    assert "available_until" in response.data["error"]["details"]


def test_product_rejects_negative_quantity(api_client, authenticate):
    profile = SellerProfileFactory(status=SellerStatus.APPROVED)
    category = ProductFactory().category
    authenticate(api_client, profile.user)

    response = api_client.post(
        PRODUCTS_URL, _payload(category=category.id, quantity_available=-1), format="json"
    )

    assert response.status_code == 400
    assert "quantity_available" in response.data["error"]["details"]


def test_write_serializer_rejects_non_positive_price():
    """Contrat défensif de validate() : prix et quantité jamais nuls (S2-12)."""
    import pytest
    from rest_framework.exceptions import ValidationError

    from apps.catalog.serializers import ProductWriteSerializer

    serializer = ProductWriteSerializer()

    with pytest.raises(ValidationError):
        serializer.validate({"price": 0})
    with pytest.raises(ValidationError):
        serializer.validate({"quantity_available": -1})


def test_expired_product_is_not_available():
    """is_available : une mise en vente passée n'est plus disponible."""
    from datetime import timedelta

    from django.utils import timezone

    product = ProductFactory(available_until=timezone.localdate() - timedelta(days=1))

    assert product.is_available is False
