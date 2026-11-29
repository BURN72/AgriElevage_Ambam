"""Filtres du catalogue (tâche S1-05)."""

import django_filters

from .models import Product


class ProductFilter(django_filters.FilterSet):
    """Filtres disponibles sur GET /products/ (query params)."""

    category = django_filters.CharFilter(field_name="category__slug", lookup_expr="exact")
    category_id = django_filters.NumberFilter(field_name="category__id")
    locality = django_filters.CharFilter(field_name="locality", lookup_expr="icontains")
    unit = django_filters.ChoiceFilter(choices=Product.Unit.choices)
    seller = django_filters.NumberFilter(field_name="seller__id")
    price_min = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    price_max = django_filters.NumberFilter(field_name="price", lookup_expr="lte")
    in_stock = django_filters.BooleanFilter(method="filter_in_stock")
    available_until = django_filters.DateFilter(field_name="available_until", lookup_expr="gte")

    class Meta:
        model = Product
        fields = (
            "category",
            "category_id",
            "locality",
            "unit",
            "seller",
            "price_min",
            "price_max",
            "in_stock",
            "available_until",
        )

    def filter_in_stock(self, queryset, name, value):
        if value:
            return queryset.filter(quantity_available__gt=0)
        return queryset
