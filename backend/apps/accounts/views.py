"""Authentication views (thin: logic lives in services.py)."""

from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import services
from .models import SellerProfile, SellerStatus
from .permissions import IsSeller
from .serializers import (
    LoginSerializer,
    LogoutSerializer,
    RegisterSerializer,
    SellerProfileSerializer,
    SellerPublicSerializer,
    UserSerializer,
    UserUpdateSerializer,
)


class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "register"

    @extend_schema(
        request=RegisterSerializer,
        responses={201: UserSerializer},
        summary="Créer un compte",
        tags=["Auth"],
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        data = {"user": UserSerializer(user).data, **services.issue_tokens(user)}
        return Response(data, status=status.HTTP_201_CREATED)


class LoginView(TokenObtainPairView):
    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = LoginSerializer
    throttle_scope = "login"

    @extend_schema(summary="Obtenir les jetons", tags=["Auth"])
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class RefreshView(TokenRefreshView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(summary="Rafraîchir le jeton d'accès", tags=["Auth"])
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=LogoutSerializer,
        responses={204: None},
        summary="Invalider le jeton de rafraîchissement",
        tags=["Auth"],
    )
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # An already invalid token means the user is effectively logged out.
        services.blacklist_refresh_token(serializer.validated_data["refresh"])
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(generics.RetrieveUpdateAPIView):
    """Read or update the profile of the connected user."""

    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "patch", "head", "options"]

    def get_serializer_class(self):
        return UserUpdateSerializer if self.request.method == "PATCH" else UserSerializer

    def get_object(self):
        return self.request.user

    @extend_schema(
        request=UserUpdateSerializer,
        responses=UserSerializer,
        summary="Modifier mon profil",
        tags=["Profils"],
    )
    def patch(self, request, *args, **kwargs):
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserSerializer(request.user).data)

    @extend_schema(summary="Consulter mon profil", tags=["Profils"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class SellerMeView(generics.RetrieveUpdateAPIView):
    """Read or update the profile of the connected seller."""

    permission_classes = [IsSeller]
    serializer_class = SellerProfileSerializer
    http_method_names = ["get", "patch", "head", "options"]

    def get_object(self):
        return services.get_or_create_seller_profile(self.request.user)

    @extend_schema(summary="Consulter mon profil vendeur", tags=["Profils"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(summary="Modifier mon profil vendeur", tags=["Profils"])
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)


class SellerPublicView(generics.RetrieveAPIView):
    """Public profile of an approved seller."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = SellerPublicSerializer
    queryset = SellerProfile.objects.filter(status=SellerStatus.APPROVED)

    @extend_schema(summary="Profil public d'un vendeur", tags=["Profils"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
