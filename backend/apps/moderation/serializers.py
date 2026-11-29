"""Sérialiseurs de la modération."""

from rest_framework import serializers

from apps.accounts.models import SellerProfile
from apps.accounts.serializers import UserSummarySerializer
from apps.catalog.models import Product

from .models import AuditLog, Report


class AdminSellerSerializer(serializers.ModelSerializer):
    """Fiche vendeur pour l'administration (GET /admin/sellers/)."""

    user = UserSummarySerializer(read_only=True)
    products_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = SellerProfile
        fields = (
            "id",
            "user",
            "business_name",
            "type",
            "locality",
            "description",
            "status",
            "validated_at",
            "created_at",
            "products_count",
        )
        read_only_fields = fields


class ProductModerateSerializer(serializers.Serializer):
    """Masquer ou rétablir un produit (PATCH /admin/products/{id}/moderate/)."""

    is_hidden = serializers.BooleanField(
        required=True,
        help_text="true pour masquer le produit, false pour le rétablir.",
    )


class ReportCreateSerializer(serializers.Serializer):
    """Création d'un signalement (POST /reports/)."""

    target_type = serializers.ChoiceField(choices=Report.Target.choices)
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), required=False)
    seller = serializers.PrimaryKeyRelatedField(
        queryset=SellerProfile.objects.all(), required=False
    )
    reason = serializers.CharField(max_length=500)

    def validate_reason(self, value: str) -> str:
        value = value.strip()
        if len(value) < 10:
            raise serializers.ValidationError("Le motif doit contenir au moins 10 caractères.")
        return value

    def validate(self, attrs: dict) -> dict:
        target_type = attrs.get("target_type")
        if target_type == Report.Target.PRODUCT and not attrs.get("product"):
            raise serializers.ValidationError({"product": ["Le produit signalé est obligatoire."]})
        if target_type == Report.Target.SELLER and not attrs.get("seller"):
            raise serializers.ValidationError({"seller": ["Le vendeur signalé est obligatoire."]})
        if target_type == Report.Target.PRODUCT and attrs.get("seller"):
            raise serializers.ValidationError({"seller": ["Indiquez un seul type de cible."]})
        if target_type == Report.Target.SELLER and attrs.get("product"):
            raise serializers.ValidationError({"product": ["Indiquez un seul type de cible."]})
        return attrs


class ReportSerializer(serializers.ModelSerializer):
    """Signalement vu par un administrateur."""

    author = UserSummarySerializer(read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True, default=None)
    seller_name = serializers.CharField(source="seller.business_name", read_only=True, default=None)
    resolved_by = UserSummarySerializer(read_only=True)

    class Meta:
        model = Report
        fields = (
            "id",
            "target_type",
            "product",
            "product_name",
            "seller",
            "seller_name",
            "reason",
            "status",
            "resolution",
            "author",
            "resolved_by",
            "resolved_at",
            "created_at",
        )
        read_only_fields = fields


class ReportResolveSerializer(serializers.Serializer):
    """Clôture d'un signalement (POST /admin/reports/{id}/resolve/)."""

    resolution = serializers.CharField(min_length=10, max_length=2000)


class AuditLogSerializer(serializers.ModelSerializer):
    """Entrée du journal d'audit (GET /admin/audit-log/)."""

    actor = UserSummarySerializer(read_only=True)

    class Meta:
        model = AuditLog
        fields = ("id", "actor", "action", "target", "details", "created_at")
        read_only_fields = fields
