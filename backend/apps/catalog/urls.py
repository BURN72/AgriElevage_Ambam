from django.urls import path

from . import views

urlpatterns = [
    path("categories/", views.CategoryListView.as_view(), name="categories-list"),
    path("products/", views.ProductListCreateView.as_view(), name="products-list"),
    path("products/<int:pk>/", views.ProductDetailView.as_view(), name="products-detail"),
    path("products/<int:pk>/images/", views.ProductImageView.as_view(), name="products-images"),
    path("sellers/me/products/", views.SellerProductListView.as_view(), name="sellers-me-products"),
]
