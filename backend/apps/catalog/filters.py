"""Search and filters of the product catalog."""

import django_filters
from django.db.models import Q

from .models import CategoryType, Product, Unit


class ProductFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search", label="Recherche")
    category = django_filters.CharFilter(method="filter_category", label="Catégorie (id ou slug)")
    category_type = django_filters.ChoiceFilter(
        field_name="category__category_type", choices=CategoryType.choices
    )
    unit = django_filters.ChoiceFilter(choices=Unit.choices)
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr="lte")
    locality = django_filters.CharFilter(lookup_expr="icontains")
    seller = django_filters.NumberFilter(field_name="seller_id")
    in_stock = django_filters.BooleanFilter(method="filter_in_stock")

    class Meta:
        model = Product
        fields = []

    def filter_search(self, queryset, name, value):
        value = value.strip()
        if not value:
            return queryset
        return queryset.filter(
            Q(name__icontains=value)
            | Q(description__icontains=value)
            | Q(category__name__icontains=value)
        )

    def filter_category(self, queryset, name, value):
        """Match the category and its sub-categories, by id or by slug."""
        lookup = Q(category__slug=value) | Q(category__parent__slug=value)
        if value.isdigit():
            lookup |= Q(category_id=int(value)) | Q(category__parent_id=int(value))
        return queryset.filter(lookup)

    def filter_in_stock(self, queryset, name, value):
        return queryset.filter(quantity__gt=0) if value else queryset.filter(quantity=0)
