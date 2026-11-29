"""Routes des profils (préfixe /api/v1/)."""

from django.urls import path

from .views import MeView, SellerMeView, SellerPublicView

app_name = "accounts"

urlpatterns = [
    path("users/me/", MeView.as_view(), name="users-me"),
    path("sellers/me/", SellerMeView.as_view(), name="seller-me"),
    path("sellers/<int:pk>/", SellerPublicView.as_view(), name="seller-public"),
]
