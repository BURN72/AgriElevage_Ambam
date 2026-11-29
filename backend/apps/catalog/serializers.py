from django.utils import timezone
from rest_framework import serializers

from .models import Category, Product, ProductImage


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "parent", "category_type"]


class CategoryShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ["id", "url", "position"]


class ProductImageUploadSerializer(serializers.Serializer):
    image = serializers.ImageField(
        error_messages={
            "required": "Choisissez une image.",
            "invalid_image": "Le fichier envoyé n'est pas une image valide.",
        }
    )


class SellerShortSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    farm_name = serializers.CharField()
    locality = serializers.CharField()


class ProductListSerializer(serializers.ModelSerializer):
    category = CategoryShortSerializer(read_only=True)
    seller = SellerShortSerializer(read_only=True)
    main_image = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "price",
            "unit",
            "quantity",
            "locality",
            "available_until",
            "category",
            "seller",
            "main_image",
            "is_active",
        ]

    def get_main_image(self, obj) -> str | None:
        # Uses the prefetched images: no extra query per product.
        images = list(obj.images.all())
        return images[0].url if images else None


class ProductDetailSerializer(ProductListSerializer):
    images = ProductImageSerializer(many=True, read_only=True)

    class Meta(ProductListSerializer.Meta):
        fields = ProductListSerializer.Meta.fields + [
            "description",
            "images",
            "is_hidden",
            "created_at",
            "updated_at",
        ]


class ProductWriteSerializer(serializers.ModelSerializer):
    price = serializers.IntegerField(
        min_value=1,
        error_messages={
            "min_value": "Le prix doit être supérieur à 0.",
            "invalid": "Le prix doit être un nombre entier en FCFA.",
        },
    )
    quantity = serializers.IntegerField(
        min_value=0,
        error_messages={"min_value": "La quantité ne peut pas être négative."},
    )

    class Meta:
        model = Product
        fields = [
            "category",
            "name",
            "description",
            "price",
            "unit",
            "quantity",
            "locality",
            "available_until",
            "is_active",
        ]

    def validate_available_until(self, value):
        if value and value < timezone.localdate():
            raise serializers.ValidationError("La date ne peut pas être dans le passé.")
        return value
