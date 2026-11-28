"""Sérialiseurs du catalogue (lecture, écriture, photos)."""

from django.utils.translation import gettext as _
from rest_framework import serializers

from .models import Category, Product, ProductImage

ALLOWED_IMAGE_TYPES = {
    "image/jpeg": "JPEG",
    "image/png": "PNG",
    "image/webp": "WebP",
}
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 Mo

IMAGE_TYPE_ERROR = _("Formats acceptés : JPEG, PNG, WebP.")
IMAGE_SIZE_ERROR = _("L'image ne doit pas dépasser 5 Mo.")


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug", "parent", "type", "is_active")
        read_only_fields = ("slug", "is_active")


class ProductImageSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(use_url=True)

    class Meta:
        model = ProductImage
        fields = ("id", "image", "order")


class ProductListSerializer(serializers.ModelSerializer):
    """Version légère pour la liste du catalogue (avec vignette)."""

    seller_name = serializers.CharField(source="seller.business_name", read_only=True)
    category = CategorySerializer(read_only=True)
    thumbnail = serializers.SerializerMethodField()
    is_available = serializers.BooleanField(read_only=True)

    class Meta:
        model = Product
        fields = (
            "id",
            "name",
            "category",
            "seller_name",
            "price",
            "unit",
            "quantity_available",
            "locality",
            "available_until",
            "is_available",
            "thumbnail",
        )

    def get_thumbnail(self, obj) -> str | None:
        image = next(iter(obj.images.all()), None)
        return image.image.url if image else None


class ProductDetailSerializer(ProductListSerializer):
    """Version détaillée d'un produit, avec toutes ses photos."""

    images = ProductImageSerializer(many=True, read_only=True)
    seller = serializers.SerializerMethodField()

    class Meta(ProductListSerializer.Meta):
        fields = ProductListSerializer.Meta.fields + (
            "description",
            "images",
            "seller",
            "is_active",
            "is_hidden",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("is_hidden", "created_at", "updated_at")

    def get_seller(self, obj) -> dict:
        profile = obj.seller
        return {
            "id": profile.id,
            "business_name": profile.business_name,
            "locality": profile.locality,
        }


class ProductWriteSerializer(serializers.ModelSerializer):
    """Création et modification d'un produit par un vendeur validé."""

    class Meta:
        model = Product
        fields = (
            "id",
            "category",
            "name",
            "description",
            "price",
            "unit",
            "quantity_available",
            "locality",
            "available_until",
        )
        read_only_fields = ("id",)

    def validate_name(self, value: str) -> str:
        value = value.strip()
        if len(value) < 3:
            raise serializers.ValidationError("Le nom doit contenir au moins 3 caractères.")
        return value

    def validate_category(self, value: Category) -> Category:
        if not value.is_active:
            raise serializers.ValidationError("Cette catégorie n'est plus disponible.")
        return value

    def validate_available_until(self, value):
        import datetime as _dt

        if value and value < _dt.date.today():
            raise serializers.ValidationError("La date de fin ne peut pas être passée.")
        return value

    def validate(self, attrs: dict) -> dict:
        price = attrs.get("price", getattr(self.instance, "price", None))
        if price is not None and price <= 0:
            raise serializers.ValidationError({"price": ["Ce champ doit être supérieur à 0."]})
        quantity = attrs.get("quantity_available", getattr(self.instance, "quantity_available", 0))
        if quantity is not None and quantity < 0:
            raise serializers.ValidationError(
                {"quantity_available": ["La quantité ne peut pas être négative."]}
            )
        return attrs


class ProductImageField(serializers.ImageField):
    """Champ image qui contrôle d'abord la taille, puis le type (sécurité, § 9)."""

    def to_internal_value(self, data):
        size = getattr(data, "size", None)
        if size is not None and size > MAX_IMAGE_SIZE:
            raise serializers.ValidationError(IMAGE_SIZE_ERROR)
        content_type = getattr(data, "content_type", "")
        if content_type and content_type not in ALLOWED_IMAGE_TYPES:
            raise serializers.ValidationError(IMAGE_TYPE_ERROR)
        return super().to_internal_value(data)


class ProductImageCreateSerializer(serializers.Serializer):
    """Ajout d'une photo à un produit (contrôle du type et de la taille)."""

    image = ProductImageField()
    order = serializers.IntegerField(min_value=0, required=False, default=0)
