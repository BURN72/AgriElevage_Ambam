"""Serializers for registration, login and the user representation."""

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from . import services
from .models import Role, SellerProfile, User
from .validators import normalize_phone


def clean_phone(value, exclude_pk=None):
    """Normalize a phone number and make sure no other account uses it."""
    try:
        phone = normalize_phone(value)
    except DjangoValidationError as exc:
        raise serializers.ValidationError(exc.messages) from exc
    others = User.objects.filter(phone=phone)
    if exclude_pk is not None:
        others = others.exclude(pk=exclude_pk)
    if others.exists():
        raise serializers.ValidationError("Ce numéro est déjà utilisé.")
    return phone


class UserSerializer(serializers.ModelSerializer):
    """Public representation of the connected user (read only)."""

    class Meta:
        model = User
        fields = [
            "id",
            "phone",
            "email",
            "first_name",
            "last_name",
            "locality",
            "role",
            "date_joined",
        ]
        read_only_fields = fields


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, style={"input_type": "password"})
    role = serializers.ChoiceField(choices=[Role.BUYER, Role.SELLER], default=Role.BUYER)

    class Meta:
        model = User
        fields = ["phone", "email", "first_name", "last_name", "role", "password"]
        extra_kwargs = {
            "phone": {"validators": []},  # uniqueness is checked in validate_phone
            "email": {"required": False},
        }

    def validate_phone(self, value):
        return clean_phone(value)

    def validate(self, attrs):
        user = User(**{k: v for k, v in attrs.items() if k != "password"})
        try:
            validate_password(attrs["password"], user=user)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": list(exc.messages)}) from exc
        return attrs

    def create(self, validated_data):
        return services.register_user(**validated_data)


class UserUpdateSerializer(serializers.ModelSerializer):
    """Fields a user may change on their own profile (role is never editable)."""

    class Meta:
        model = User
        fields = ["phone", "email", "first_name", "last_name", "locality"]
        extra_kwargs = {"phone": {"validators": []}}

    def validate_phone(self, value):
        return clean_phone(value, exclude_pk=self.instance.pk)


class SellerProfileSerializer(serializers.ModelSerializer):
    """Private profile of the seller (status is managed by administrators)."""

    class Meta:
        model = SellerProfile
        fields = [
            "id",
            "farm_name",
            "seller_type",
            "locality",
            "description",
            "status",
            "validated_at",
        ]
        read_only_fields = ["id", "status", "validated_at"]


class SellerPublicSerializer(serializers.ModelSerializer):
    """Public profile: no phone number, no internal status."""

    class Meta:
        model = SellerProfile
        fields = ["id", "farm_name", "seller_type", "locality", "description"]
        read_only_fields = fields


class LoginSerializer(TokenObtainPairSerializer):
    """Login with phone + password; returns the tokens and the user."""

    default_error_messages = {
        "no_active_account": "Téléphone ou mot de passe incorrect.",
    }

    def validate(self, attrs):
        try:
            attrs["phone"] = normalize_phone(attrs.get("phone"))
        except DjangoValidationError:
            # Same message as a wrong password: do not reveal which part is wrong.
            raise AuthenticationFailed(
                self.error_messages["no_active_account"], "no_active_account"
            ) from None
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()
