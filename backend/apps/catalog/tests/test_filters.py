import pytest
from django.urls import reverse

from apps.catalog.models import CategoryType

from .factories import CategoryFactory, ProductFactory

pytestmark = pytest.mark.django_db


def ids(api_client, **params):
    response = api_client.get(reverse("products-list"), params)
    assert response.status_code == 200
    return [p["id"] for p in response.data["results"]]


def test_search_by_name_description_or_category(api_client):
    banana = ProductFactory(name="Banane plantain")
    honey = ProductFactory(name="Miel", description="Miel de forêt")
    ProductFactory(name="Manioc", category=CategoryFactory(name="Tubercules"))

    assert ids(api_client, search="banane") == [banana.id]
    assert ids(api_client, search="DE FOR") == [honey.id]
    assert len(ids(api_client, search="tubercules")) == 1


def test_blank_search_returns_everything(api_client):
    ProductFactory.create_batch(2)
    assert len(ids(api_client, search="  ")) == 2


def test_filter_by_category_id_slug_and_children(api_client):
    parent = CategoryFactory(slug="cereales")
    child = CategoryFactory(parent=parent)
    in_parent = ProductFactory(category=parent)
    in_child = ProductFactory(category=child)
    ProductFactory()

    assert set(ids(api_client, category="cereales")) == {in_parent.id, in_child.id}
    assert set(ids(api_client, category=parent.id)) == {in_parent.id, in_child.id}
    assert ids(api_client, category=child.slug) == [in_child.id]


def test_filter_by_category_type(api_client):
    animal = ProductFactory(category=CategoryFactory(category_type=CategoryType.LIVESTOCK))
    ProductFactory()
    assert ids(api_client, category_type="livestock") == [animal.id]


def test_filter_by_price_range(api_client):
    cheap = ProductFactory(price=500)
    mid = ProductFactory(price=1500)
    ProductFactory(price=9000)

    assert set(ids(api_client, min_price=500, max_price=1500)) == {cheap.id, mid.id}
    assert len(ids(api_client, min_price=2000)) == 1


def test_filter_by_locality_unit_and_seller(api_client):
    a = ProductFactory(locality="Ambam", unit="kg")
    b = ProductFactory(locality="Ebolowa", unit="piece")

    assert ids(api_client, locality="ambam") == [a.id]
    assert ids(api_client, unit="piece") == [b.id]
    assert ids(api_client, seller=b.seller_id) == [b.id]


def test_filter_in_stock(api_client):
    available = ProductFactory(quantity=5)
    sold_out = ProductFactory(quantity=0)
    assert ids(api_client, in_stock="true") == [available.id]
    assert ids(api_client, in_stock="false") == [sold_out.id]


def test_invalid_choice_returns_400(api_client):
    response = api_client.get(reverse("products-list"), {"unit": "tonne"})
    assert response.status_code == 400


def test_ordering_by_price(api_client):
    low = ProductFactory(price=100)
    high = ProductFactory(price=900)
    assert ids(api_client, ordering="price") == [low.id, high.id]
    assert ids(api_client, ordering="-price") == [high.id, low.id]


def test_filters_combine(api_client):
    match = ProductFactory(name="Poulet", price=3000, locality="Ambam")
    ProductFactory(name="Poulet", price=9000, locality="Ambam")
    ProductFactory(name="Poulet", price=3000, locality="Kribi")
    assert ids(api_client, search="poulet", max_price=5000, locality="Ambam") == [match.id]
