"""Sérialiseurs des comptes : inscription, connexion, profils."""

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.common.choices import Role

from .models import SellerProfile, User
from .services import create_account, normalize_phone


class UserSummarySerializer(serializers.ModelSerializer):
    """Résumé d'un compte renvoyé par l'API."""

    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = ("id", "phone", "email", "first_name", "last_name", "full_name", "role")
        read_only_fields = ("id", "phone", "role")


class RegisterSerializer(serializers.Serializer):
    """Création d'un compte acheteur ou vendeur (POST /auth/register/)."""

    phone = serializers.CharField(max_length=20)
    password = serializers.CharField(write_only=True, min_length=8, max_length=128)
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    email = serializers.EmailField(required=False, allow_blank=True, default="")
    role = serializers.ChoiceField(choices=(Role.BUYER, Role.SELLER), default=Role.BUYER)
    business_name = serializers.CharField(
        max_length=150,
        required=False,
        allow_blank=True,
        default="",
        help_text="Obligatoire si le rôle est « vendeur ».",
    )
    locality = serializers.CharField(max_length=150, required=False, allow_blank=True, default="")

    def validate_phone(self, value: str) -> str:
        phone = normalize_phone(value)
        if User.objects.filter(phone=phone).exists():
            raise serializers.ValidationError("Un compte existe déjà avec ce numéro.")
        return phone

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value

    def validate(self, attrs: dict) -> dict:
        if attrs.get("role") == Role.SELLER and not attrs.get("business_name", "").strip():
            raise serializers.ValidationError(
                {"business_name": ["Le nom de l'exploitation est obligatoire pour un vendeur."]}
            )
        return attrs

    def create(self, validated_data: dict) -> User:
        return create_account(
            phone=validated_data["phone"],
            password=validated_data["password"],
            first_name=validated_data["first_name"],
            last_name=validated_data["last_name"],
            role=validated_data["role"],
            email=validated_data.get("email") or None,
            business_name=validated_data.get("business_name", "").strip() or None,
            locality=validated_data.get("locality", "").strip(),
        )


class LoginSerializer(TokenObtainPairSerializer):
    """Connexion par numéro de téléphone + mot de passe (POST /auth/login/)."""

    def validate(self, attrs: dict) -> dict:
        # Le client peut envoyer « 650000000 » : on le ramène au format stocké.
        raw_phone = attrs.get(User.USERNAME_FIELD, "")
        attrs[User.USERNAME_FIELD] = normalize_phone(raw_phone)
        data = super().validate(attrs)
        data["user"] = UserSummarySerializer(self.user).data
        return data


class LogoutSerializer(serializers.Serializer):
    """Invalidation du jeton de rafraîchissement (POST /auth/logout/)."""

    refresh = serializers.CharField()


class ProfileSerializer(serializers.ModelSerializer):
    """Consultation et modification de son profil (GET, PATCH /users/me/)."""

    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "phone",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "role",
            "date_joined",
        )
        read_only_fields = ("id", "phone", "role", "date_joined")


class SellerProfileSerializer(serializers.ModelSerializer):
    """Profil vendeur consulté et modifié par son propriétaire (GET, PATCH /sellers/me/)."""

    user = UserSummarySerializer(read_only=True)

    class Meta:
        model = SellerProfile
        fields = (
            "id",
            "user",
            "business_name",
            "type",
            "locality",
            "description",
            "status",
            "validated_at",
            "created_at",
        )
        read_only_fields = ("id", "user", "status", "validated_at", "created_at")


class SellerPublicSerializer(serializers.ModelSerializer):
    """Profil public d'un vendeur (GET /sellers/{id}/)."""

    class Meta:
        model = SellerProfile
        fields = ("id", "business_name", "type", "locality", "description", "validated_at")
