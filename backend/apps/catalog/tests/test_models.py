"""Tests unitaires des modèles du catalogue (S2-12 : logique de sauvegarde et disponibilité)."""

from datetime import timedelta

import pytest
from django.utils import timezone

from ..models import Category, Product, ProductImage
from .factories import CategoryFactory, ProductFactory

pytestmark = pytest.mark.django_db


def test_category_generates_slug_from_name():
    category = CategoryFactory(name="Légumes frais")

    assert category.slug == "legumes-frais"


def test_category_keeps_explicit_slug():
    category = CategoryFactory(name="Légumes frais", slug="autre-slug")

    assert category.slug == "autre-slug"


def test_category_similar_names_get_unique_slugs():
    """Deux libellés distincts peuvent produire le même slug : il doit être unique."""
    first = CategoryFactory(name="Légumes frais")
    second = CategoryFactory(name="Legumes frais")

    assert first.slug == "legumes-frais"
    assert second.slug == "legumes-frais-2"


def test_category_str_returns_name():
    assert str(Category(name="Maïs")) == "Maïs"


def test_product_str_shows_name_and_unit():
    product = ProductFactory(name="Maïs frais", unit=Product.Unit.KG)

    assert str(product) == "Maïs frais (Kilogramme)"


def test_product_image_str_shows_order():
    image = ProductImage(product=ProductFactory(), order=3)

    assert str(image) == f"Photo 3 de {image.product_id}"


def test_is_available_is_true_for_healthy_product():
    assert ProductFactory(quantity_available=10).is_available is True


@pytest.mark.parametrize(
    "overrides",
    [
        {"is_active": False},
        {"is_hidden": True},
        {"quantity_available": 0},
        {"available_until": timezone.localdate() - timedelta(days=1)},
    ],
    ids=["inactive", "hidden", "out-of-stock", "expired"],
)
def test_is_available_is_false_when_not_sellable(overrides):
    assert ProductFactory(**overrides).is_available is False
