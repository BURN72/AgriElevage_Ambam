from rest_framework import serializers


class DashboardPeriodSerializer(serializers.Serializer):
    period = serializers.ChoiceField(
        choices=["7d", "30d", "90d"],
        default="30d",
        required=False,
        error_messages={"invalid_choice": "Période invalide. Utilisez 7d, 30d ou 90d."},
    )


class DashboardExportSerializer(serializers.Serializer):
    file_format = serializers.ChoiceField(
        choices=["csv", "pdf"],
        default="csv",
        required=False,
        error_messages={"invalid_choice": "Format invalide. Utilisez csv ou pdf."},
    )


class SellerInfoSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    business_name = serializers.CharField(allow_blank=True)
    location = serializers.CharField(allow_blank=True)


class DashboardSummaryValuesSerializer(serializers.Serializer):
    active_products = serializers.IntegerField()
    orders_count = serializers.IntegerField()
    revenue = serializers.IntegerField()


class DashboardSummaryResponseSerializer(serializers.Serializer):
    period = serializers.CharField()
    seller = SellerInfoSerializer()
    summary = DashboardSummaryValuesSerializer()


class SalesByDaySerializer(serializers.Serializer):
    day = serializers.CharField()
    orders = serializers.IntegerField()
    revenue = serializers.IntegerField()


class SalesByProductSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    name = serializers.CharField()
    orders = serializers.IntegerField()
    revenue = serializers.IntegerField()


class DashboardSalesPayloadSerializer(serializers.Serializer):
    by_day = SalesByDaySerializer(many=True)
    by_product = SalesByProductSerializer(many=True)


class DashboardMetaSerializer(serializers.Serializer):
    simulated = serializers.BooleanField()
    notes = serializers.CharField()


class DashboardSalesResponseSerializer(serializers.Serializer):
    period = serializers.CharField()
    sales = DashboardSalesPayloadSerializer()
    meta = DashboardMetaSerializer()


class LowStockItemSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    name = serializers.CharField()
    unit = serializers.CharField()
    quantity_available = serializers.IntegerField()
    threshold = serializers.IntegerField()
    category = serializers.CharField()


class DashboardLowStockResponseSerializer(serializers.Serializer):
    threshold = serializers.IntegerField()
    count = serializers.IntegerField()
    items = LowStockItemSerializer(many=True)
    notifications_created = serializers.IntegerField()
    message = serializers.CharField()
