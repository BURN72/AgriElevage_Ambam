"""Modèles du catalogue : catégories, produits et photos.

Références : docs/03-architecture.md, tâche S1-04.
"""

from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.text import slugify

from apps.accounts.models import SellerProfile


class Category(models.Model):
    """Catégorie de produits, éventuellement hiérarchisée."""

    class Type(models.TextChoices):
        AGRICULTURE = "agriculture", "Agriculture"
        LIVESTOCK = "livestock", "Élevage"

    name = models.CharField("nom", max_length=100, unique=True)
    slug = models.SlugField("slug", max_length=120, unique=True, blank=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="children",
        verbose_name="catégorie parente",
    )
    type = models.CharField("type", max_length=20, choices=Type.choices, default=Type.AGRICULTURE)
    is_active = models.BooleanField("active", default=True)
    created_at = models.DateTimeField("date de création", auto_now_add=True)

    class Meta:
        verbose_name = "catégorie"
        verbose_name_plural = "catégories"
        ordering = ("name",)

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)[:110] or "categorie"
            slug, suffix = base, 1
            while Category.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                suffix += 1
                slug = f"{base}-{suffix}"
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.name


class Product(models.Model):
    """Produit publié par un vendeur validé."""

    class Unit(models.TextChoices):
        KG = "kg", "Kilogramme"
        PIECE = "piece", "Pièce"
        LOT = "lot", "Lot"

    seller = models.ForeignKey(
        SellerProfile,
        on_delete=models.CASCADE,
        related_name="products",
        verbose_name="vendeur",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="catégorie",
    )
    name = models.CharField("nom", max_length=150)
    description = models.TextField("description", blank=True)
    price = models.PositiveIntegerField(
        "prix (FCFA)",
        validators=[MinValueValidator(1)],
        help_text="Montant entier en FCFA, sans décimales.",
    )
    unit = models.CharField("unité", max_length=10, choices=Unit.choices, default=Unit.KG)
    quantity_available = models.PositiveIntegerField("quantité disponible", default=0)
    locality = models.CharField("localité", max_length=150, blank=True)
    available_until = models.DateField(
        "disponible jusqu'au",
        null=True,
        blank=True,
        help_text="Date limite de mise en vente.",
    )
    is_active = models.BooleanField("actif", default=True)
    is_hidden = models.BooleanField("masqué (modération)", default=False)
    created_at = models.DateTimeField("date de création", auto_now_add=True)
    updated_at = models.DateTimeField("date de mise à jour", auto_now=True)

    class Meta:
        verbose_name = "produit"
        verbose_name_plural = "produits"
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=["is_active", "is_hidden"]),
            models.Index(fields=["locality"]),
            models.Index(fields=["price"]),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.get_unit_display()})"

    @property
    def is_available(self) -> bool:
        """Actif, non masqué, en stock et encore dans la fenêtre de mise en vente."""
        if not self.is_active or self.is_hidden or self.quantity_available <= 0:
            return False
        if self.available_until and self.available_until < timezone.localdate():
            return False
        return True


class ProductImage(models.Model):
    """Photo d'un produit, ordonnée (la première sert de vignette)."""

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="images",
        verbose_name="produit",
    )
    image = models.ImageField("image", upload_to="products/%Y/%m/")
    order = models.PositiveIntegerField("ordre", default=0)
    created_at = models.DateTimeField("date d'ajout", auto_now_add=True)

    class Meta:
        verbose_name = "photo de produit"
        verbose_name_plural = "photos de produits"
        ordering = ("order", "created_at")

    def __str__(self) -> str:
        return f"Photo {self.order} de {self.product_id}"
