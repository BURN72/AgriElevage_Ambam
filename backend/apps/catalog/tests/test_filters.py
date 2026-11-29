"""Tâche S1-05 : recherche, filtres et tri du catalogue."""

import pytest

from .factories import CategoryFactory, ProductFactory, SellerProfileFactory

pytestmark = pytest.mark.django_db

PRODUCTS_URL = "/api/v1/products/"


@pytest.fixture
def catalogue(db):
    tomates = CategoryFactory(name="Tomates")
    poulets = CategoryFactory(name="Poulets")
    seller = SellerProfileFactory(locality="Ambam")
    ProductFactory(
        seller=seller,
        name="Tomates roses",
        category=tomates,
        price=1500,
        locality="Ambam",
        unit="kg",
        quantity_available=20,
    )
    ProductFactory(
        seller=seller,
        name="Tomates vertes",
        category=tomates,
        price=900,
        locality="Kye-Ossi",
        unit="lot",
        quantity_available=0,
    )
    ProductFactory(
        seller=seller,
        name="Poulet bicyclette",
        category=poulets,
        price=5000,
        locality="Ambam",
        unit="piece",
        quantity_available=3,
    )


def test_search_by_keyword(api_client, catalogue):
    response = api_client.get(PRODUCTS_URL, {"search": "bicyclette"})

    assert response.status_code == 200
    assert response.data["count"] == 1
    assert response.data["results"][0]["name"] == "Poulet bicyclette"


def test_filter_by_category_slug(api_client, catalogue):
    response = api_client.get(PRODUCTS_URL, {"category": "poulets"})

    assert response.data["count"] == 1
    assert response.data["results"][0]["name"] == "Poulet bicyclette"


def test_filter_by_locality(api_client, catalogue):
    response = api_client.get(PRODUCTS_URL, {"locality": "kye"})

    assert response.data["count"] == 1
    assert response.data["results"][0]["name"] == "Tomates vertes"


def test_filter_by_unit_and_stock(api_client, catalogue):
    by_unit = api_client.get(PRODUCTS_URL, {"unit": "kg"})
    assert by_unit.data["count"] == 1

    in_stock = api_client.get(PRODUCTS_URL, {"in_stock": "true"})
    assert in_stock.data["count"] == 2


def test_filter_by_price_range(api_client, catalogue):
    response = api_client.get(PRODUCTS_URL, {"price_min": 1000, "price_max": 2000})

    assert response.data["count"] == 1
    assert response.data["results"][0]["name"] == "Tomates roses"


def test_ordering_by_price(api_client, catalogue):
    response = api_client.get(PRODUCTS_URL, {"ordering": "price"})

    prices = [item["price"] for item in response.data["results"]]
    assert prices == sorted(prices)

    descending = api_client.get(PRODUCTS_URL, {"ordering": "-price"})
    assert descending.data["results"][0]["price"] == 5000


def test_pagination_is_present(api_client, catalogue):
    response = api_client.get(PRODUCTS_URL)

    assert set(response.data) >= {"count", "next", "previous", "results"}
    assert response.data["count"] == 3
