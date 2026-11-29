import pytest
from django.urls import reverse

from apps.accounts.models import SellerStatus
from apps.accounts.tests.factories import SellerProfileFactory, UserFactory
from apps.catalog.models import Product

from .factories import (
    ApprovedSellerProfileFactory,
    CategoryFactory,
    ProductFactory,
    ProductImageFactory,
)

pytestmark = pytest.mark.django_db

LIST_URL = "products-list"


def auth(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


def payload(category, **extra):
    data = {
        "category": category.id,
        "name": "Régime de plantain",
        "description": "Plantain mûr",
        "price": 2500,
        "unit": "piece",
        "quantity": 20,
        "locality": "Ambam",
    }
    data.update(extra)
    return data


# ---------- public reading ----------


def test_public_list_hides_inactive_hidden_and_unapproved(api_client):
    visible = ProductFactory()
    ProductFactory(is_active=False)
    ProductFactory(is_hidden=True)
    ProductFactory(seller=SellerProfileFactory(status=SellerStatus.PENDING))
    ProductFactory(seller=SellerProfileFactory(status=SellerStatus.SUSPENDED))

    response = api_client.get(reverse(LIST_URL))

    assert response.status_code == 200
    assert [p["id"] for p in response.data["results"]] == [visible.id]


def test_list_is_paginated_by_20(api_client):
    ProductFactory.create_batch(21)
    response = api_client.get(reverse(LIST_URL))
    assert response.data["count"] == 21
    assert len(response.data["results"]) == 20


def test_list_avoids_n_plus_one(api_client, django_assert_max_num_queries):
    for _ in range(5):
        ProductImageFactory(product=ProductFactory())
    with django_assert_max_num_queries(4):
        api_client.get(reverse(LIST_URL))


def test_list_exposes_main_image(api_client):
    product = ProductFactory()
    image = ProductImageFactory(product=product, position=0)
    response = api_client.get(reverse(LIST_URL))
    assert response.data["results"][0]["main_image"] == image.url


def test_detail_is_public(api_client):
    product = ProductFactory()
    response = api_client.get(reverse("products-detail", args=[product.id]))
    assert response.status_code == 200
    assert response.data["name"] == product.name


def test_detail_of_hidden_product_is_404_for_public(api_client):
    product = ProductFactory(is_hidden=True)
    response = api_client.get(reverse("products-detail", args=[product.id]))
    assert response.status_code == 404
    assert response.data["error"]["code"] == "not_found"


def test_owner_still_sees_own_hidden_product(api_client):
    product = ProductFactory(is_hidden=True)
    auth(api_client, product.seller.user)
    response = api_client.get(reverse("products-detail", args=[product.id]))
    assert response.status_code == 200


def test_categories_are_public(api_client):
    CategoryFactory()
    response = api_client.get(reverse("categories-list"))
    assert response.status_code == 200
    assert response.data["count"] == 1


# ---------- publishing ----------


def test_approved_seller_can_publish(api_client):
    seller = ApprovedSellerProfileFactory()
    category = CategoryFactory()
    auth(api_client, seller.user)

    response = api_client.post(reverse(LIST_URL), payload(category), format="json")

    assert response.status_code == 201
    product = Product.objects.get()
    assert product.seller == seller
    assert product.price == 2500


def test_anonymous_cannot_publish(api_client):
    response = api_client.post(reverse(LIST_URL), payload(CategoryFactory()), format="json")
    assert response.status_code == 401
    assert response.data["error"]["code"] == "not_authenticated"


def test_buyer_cannot_publish(api_client):
    auth(api_client, UserFactory())
    response = api_client.post(reverse(LIST_URL), payload(CategoryFactory()), format="json")
    assert response.status_code == 403


@pytest.mark.parametrize(
    "status", [SellerStatus.PENDING, SellerStatus.REJECTED, SellerStatus.SUSPENDED]
)
def test_unapproved_seller_cannot_publish(api_client, status):
    profile = SellerProfileFactory(status=status)
    auth(api_client, profile.user)
    response = api_client.post(reverse(LIST_URL), payload(CategoryFactory()), format="json")
    assert response.status_code == 403
    assert not Product.objects.exists()


@pytest.mark.parametrize(
    ("field", "value"),
    [("price", 0), ("price", -5), ("price", "abc"), ("quantity", -1), ("name", "")],
)
def test_invalid_values_are_refused(api_client, field, value):
    seller = ApprovedSellerProfileFactory()
    auth(api_client, seller.user)
    response = api_client.post(
        reverse(LIST_URL), payload(CategoryFactory(), **{field: value}), format="json"
    )
    assert response.status_code == 400
    assert field in response.data["error"]["details"]


def test_past_availability_date_is_refused(api_client):
    seller = ApprovedSellerProfileFactory()
    auth(api_client, seller.user)
    response = api_client.post(
        reverse(LIST_URL),
        payload(CategoryFactory(), available_until="2000-01-01"),
        format="json",
    )
    assert response.status_code == 400


def test_decimal_price_is_refused(api_client):
    seller = ApprovedSellerProfileFactory()
    auth(api_client, seller.user)
    response = api_client.post(
        reverse(LIST_URL), payload(CategoryFactory(), price="12.5"), format="json"
    )
    assert response.status_code == 400


# ---------- update and removal ----------


def test_owner_can_update(api_client):
    product = ProductFactory()
    auth(api_client, product.seller.user)
    response = api_client.patch(
        reverse("products-detail", args=[product.id]), {"price": 3000}, format="json"
    )
    assert response.status_code == 200
    product.refresh_from_db()
    assert product.price == 3000


def test_other_seller_cannot_update(api_client):
    product = ProductFactory()
    auth(api_client, ApprovedSellerProfileFactory().user)
    response = api_client.patch(
        reverse("products-detail", args=[product.id]), {"price": 1}, format="json"
    )
    assert response.status_code == 403
    product.refresh_from_db()
    assert product.price == 1000


def test_other_seller_cannot_delete(api_client):
    product = ProductFactory()
    auth(api_client, ApprovedSellerProfileFactory().user)
    response = api_client.delete(reverse("products-detail", args=[product.id]))
    assert response.status_code == 403
    product.refresh_from_db()
    assert product.is_active is True


def test_anonymous_cannot_update(api_client):
    product = ProductFactory()
    response = api_client.patch(reverse("products-detail", args=[product.id]), {"price": 1})
    assert response.status_code == 401


def test_delete_deactivates_instead_of_deleting(api_client):
    product = ProductFactory()
    auth(api_client, product.seller.user)
    response = api_client.delete(reverse("products-detail", args=[product.id]))
    assert response.status_code == 204
    product.refresh_from_db()
    assert product.is_active is False
    assert Product.objects.filter(pk=product.pk).exists()


def test_suspended_seller_cannot_update(api_client):
    product = ProductFactory(seller=SellerProfileFactory(status=SellerStatus.SUSPENDED))
    auth(api_client, product.seller.user)
    response = api_client.patch(
        reverse("products-detail", args=[product.id]), {"price": 1}, format="json"
    )
    assert response.status_code == 403


# ---------- my products ----------


def test_my_products_lists_only_own_including_inactive(api_client):
    seller = ApprovedSellerProfileFactory()
    mine = ProductFactory(seller=seller)
    inactive = ProductFactory(seller=seller, is_active=False)
    ProductFactory()
    auth(api_client, seller.user)

    response = api_client.get(reverse("sellers-me-products"))

    assert response.status_code == 200
    assert {p["id"] for p in response.data["results"]} == {mine.id, inactive.id}


def test_my_products_forbidden_for_buyer(api_client):
    auth(api_client, UserFactory())
    assert api_client.get(reverse("sellers-me-products")).status_code == 403
