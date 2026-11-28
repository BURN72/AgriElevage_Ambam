"""Fabriques de données de test pour le catalogue."""

import factory

from apps.accounts.tests.factories import SellerProfileFactory  # noqa: F401

from ..models import Category, Product


class CategoryFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Category

    name = factory.Sequence(lambda n: f"Catégorie {n}")
    type = Category.Type.AGRICULTURE


class ProductFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Product

    seller = factory.SubFactory(SellerProfileFactory)
    category = factory.SubFactory(CategoryFactory)
    name = "Maïs frais"
    description = "Maïs récolté le matin."
    price = 1000
    unit = Product.Unit.KG
    quantity_available = 50
    locality = "Ambam"
