import factory

from apps.accounts.models import SellerStatus
from apps.accounts.tests.factories import SellerProfileFactory
from apps.catalog.models import Category, CategoryType, Product, ProductImage


class CategoryFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Category

    name = factory.Sequence(lambda n: f"Catégorie {n}")
    slug = factory.Sequence(lambda n: f"categorie-{n}")
    category_type = CategoryType.AGRICULTURE


class ApprovedSellerProfileFactory(SellerProfileFactory):
    status = SellerStatus.APPROVED


class ProductFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Product

    seller = factory.SubFactory(ApprovedSellerProfileFactory)
    category = factory.SubFactory(CategoryFactory)
    name = factory.Sequence(lambda n: f"Produit {n}")
    description = "Produit frais d'Ambam"
    price = 1000
    quantity = 10
    locality = "Ambam"


class ProductImageFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = ProductImage

    product = factory.SubFactory(ProductFactory)
    public_id = factory.Sequence(lambda n: f"agrielevage/products/img{n}")
    url = factory.Sequence(lambda n: f"https://res.cloudinary.com/demo/img{n}.jpg")
