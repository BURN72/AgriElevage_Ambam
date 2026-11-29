"""Serializers for registration, login and the user representation."""

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Role, User
from .validators import normalize_phone


class UserSerializer(serializers.ModelSerializer):
    """Public representation of the connected user (read only)."""

    class Meta:
        model = User
        fields = ["id", "phone", "email", "first_name", "last_name", "role", "date_joined"]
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
        try:
            phone = normalize_phone(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages) from exc
        if User.objects.filter(phone=phone).exists():
            raise serializers.ValidationError("Ce numéro est déjà utilisé.")
        return phone

    def validate(self, attrs):
        user = User(**{k: v for k, v in attrs.items() if k != "password"})
        try:
            validate_password(attrs["password"], user=user)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": list(exc.messages)}) from exc
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)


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
