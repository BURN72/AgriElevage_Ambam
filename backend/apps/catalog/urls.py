"""Routes du catalogue (préfixe /api/v1/)."""

from django.urls import path

from .views import (
    CategoryListView,
    ProductDetailView,
    ProductImagesView,
    ProductListCreateView,
    SellerProductsView,
)

app_name = "catalog"

urlpatterns = [
    path("categories/", CategoryListView.as_view(), name="categories"),
    path("products/", ProductListCreateView.as_view(), name="products"),
    path("products/<int:pk>/", ProductDetailView.as_view(), name="product-detail"),
    path("products/<int:pk>/images/", ProductImagesView.as_view(), name="product-images"),
    path("sellers/me/products/", SellerProductsView.as_view(), name="seller-products"),
]
