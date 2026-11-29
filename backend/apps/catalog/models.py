"""Catalog models: categories, products and product images."""

from django.db import models
from django.db.models import Q

from apps.accounts.models import SellerStatus


class CategoryType(models.TextChoices):
    AGRICULTURE = "agriculture", "Agriculture"
    LIVESTOCK = "livestock", "Élevage"


class Unit(models.TextChoices):
    KG = "kg", "Kilogramme"
    PIECE = "piece", "Pièce"
    LOT = "lot", "Lot"


class Category(models.Model):
    name = models.CharField("nom", max_length=100)
    slug = models.SlugField("identifiant", max_length=120, unique=True)
    parent = models.ForeignKey(
        "self", on_delete=models.PROTECT, null=True, blank=True, related_name="children"
    )
    category_type = models.CharField("type", max_length=12, choices=CategoryType.choices)

    class Meta:
        verbose_name = "catégorie"
        verbose_name_plural = "catégories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class ProductQuerySet(models.QuerySet):
    def public(self):
        """Products visible to everybody in the catalog."""
        return self.filter(is_active=True, is_hidden=False, seller__status=SellerStatus.APPROVED)

    def visible_to(self, user):
        """Public products plus the user's own products (any state)."""
        if user is not None and user.is_authenticated:
            return self.filter(
                Q(is_active=True, is_hidden=False, seller__status=SellerStatus.APPROVED)
                | Q(seller__user=user)
            )
        return self.public()


class Product(models.Model):
    seller = models.ForeignKey(
        "accounts.SellerProfile",
        on_delete=models.PROTECT,  # a product is never physically removed with its seller
        related_name="products",
    )
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    name = models.CharField("nom", max_length=150)
    description = models.TextField("description", blank=True, default="")
    price = models.PositiveIntegerField("prix unitaire (FCFA)")
    unit = models.CharField("unité", max_length=5, choices=Unit.choices, default=Unit.KG)
    quantity = models.PositiveIntegerField("quantité disponible", default=0)
    locality = models.CharField("localité", max_length=100, blank=True, default="")
    available_until = models.DateField("disponible jusqu'au", null=True, blank=True)
    is_active = models.BooleanField("actif", default=True)
    is_hidden = models.BooleanField("masqué par la modération", default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = ProductQuerySet.as_manager()

    class Meta:
        verbose_name = "produit"
        verbose_name_plural = "produits"
        ordering = ["-created_at", "-id"]
        indexes = [
            models.Index(fields=["is_active", "is_hidden"]),
            models.Index(fields=["price"]),
        ]

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    public_id = models.CharField("identifiant Cloudinary", max_length=255)
    url = models.URLField("adresse", max_length=500)
    position = models.PositiveSmallIntegerField("ordre", default=0)

    class Meta:
        verbose_name = "image de produit"
        verbose_name_plural = "images de produit"
        ordering = ["position", "id"]

    def __str__(self):
        return self.public_id
