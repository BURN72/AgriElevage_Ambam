from django.contrib import admin

from .models import Category, Product, ProductImage


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "type", "parent", "is_active")
    list_filter = ("type", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "seller",
        "category",
        "price",
        "unit",
        "quantity_available",
        "is_active",
        "is_hidden",
    )
    list_filter = ("is_active", "is_hidden", "unit", "category")
    search_fields = ("name", "seller__business_name")
    inlines = (ProductImageInline,)
