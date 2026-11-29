"""Vues des comptes : elles restent fines, la logique métier est dans services.py."""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics, status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.common.choices import SellerStatus
from apps.common.permissions import IsSeller

from .models import SellerProfile, User
from .serializers import (
    LoginSerializer,
    LogoutSerializer,
    ProfileSerializer,
    RegisterSerializer,
    SellerProfileSerializer,
    SellerPublicSerializer,
    UserSummarySerializer,
)


@extend_schema(tags=["Authentification"])
class RegisterView(generics.CreateAPIView):
    """POST /auth/register/ — Créer un compte acheteur ou vendeur (public)."""

    serializer_class = RegisterSerializer
    permission_classes = (AllowAny,)
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "register"

    @extend_schema(responses={201: UserSummarySerializer})
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


@extend_schema(tags=["Authentification"])
class LoginView(TokenObtainPairView):
    """POST /auth/login/ — Obtenir les jetons JWT (public)."""

    serializer_class = LoginSerializer
    permission_classes = (AllowAny,)
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "login"


@extend_schema(tags=["Authentification"])
class RefreshView(TokenRefreshView):
    """POST /auth/refresh/ — Rafraîchir le jeton d'accès (public)."""


@extend_schema(tags=["Authentification"])
class LogoutView(APIView):
    """POST /auth/logout/ — Invalider le jeton de rafraîchissement (connecté)."""

    @extend_schema(request=LogoutSerializer, responses={204: None})
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            RefreshToken(serializer.validated_data["refresh"]).blacklist()
        except Exception:  # jeton déjà invalide ou expiré
            raise ValidationError({"refresh": ["Jeton invalide ou déjà expiré."]}) from None
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema(tags=["Profils"])
class MeView(generics.RetrieveUpdateAPIView):
    """GET, PATCH /users/me/ — Consulter ou modifier son profil."""

    serializer_class = ProfileSerializer
    # docs/03-architecture.md : seulement GET et PATCH sur ce point d'entrée.
    http_method_names = ("get", "patch", "head", "options")

    def get_object(self) -> User:
        return self.request.user


@extend_schema(tags=["Profils"])
@extend_schema_view(
    get=extend_schema(summary="Consulter mon profil vendeur"),
    patch=extend_schema(summary="Modifier mon profil vendeur"),
)
class SellerMeView(generics.RetrieveUpdateAPIView):
    """GET, PATCH /sellers/me/ — Profil vendeur (vendeur)."""

    serializer_class = SellerProfileSerializer
    permission_classes = (IsSeller,)
    http_method_names = ("get", "patch", "head", "options")

    def get_object(self) -> SellerProfile:
        try:
            return self.request.user.seller_profile
        except SellerProfile.DoesNotExist:
            raise NotFound("Aucun profil vendeur n'est associé à ce compte.") from None


@extend_schema(tags=["Profils"])
class SellerPublicView(generics.RetrieveAPIView):
    """GET /sellers/{id}/ — Profil public d'un vendeur validé (public)."""

    serializer_class = SellerPublicSerializer
    permission_classes = (AllowAny,)
    queryset = SellerProfile.objects.filter(status=SellerStatus.APPROVED)
