from django.contrib import admin

from .models import Category, Product, ProductImage


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "category_type", "parent"]
    list_filter = ["category_type"]
    prepopulated_fields = {"slug": ("name",)}


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 0


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "seller",
        "category",
        "price",
        "unit",
        "quantity",
        "is_active",
        "is_hidden",
    ]
    list_filter = ["is_active", "is_hidden", "category"]
    search_fields = ["name", "seller__farm_name"]
    inlines = [ProductImageInline]
