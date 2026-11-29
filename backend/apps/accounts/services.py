"""Logique métier des comptes (vues fines : toute la logique est ici)."""

import re

from django.db import transaction
from django.utils.translation import gettext as _
from rest_framework.exceptions import ValidationError

from apps.common.choices import Role, SellerType

from .models import SellerProfile, User

# Format accepté : 6XXXXXXXX (local), 06XXXXXXXX ou +2376XXXXXXXX
_PHONE_RE = re.compile(r"^(?:\+237|00237|0)?([2-9]\d{8})$")

PHONE_FORMAT_ERROR = _("Numéro invalide. Exemples acceptés : 650000000, 0650000000, +237650000000.")


def normalize_phone(raw: str) -> str:
    """Ramène le numéro au format international ``+237XXXXXXXXX`` ou lève une erreur."""
    cleaned = re.sub(r"[\s.\-()]", "", raw or "")
    match = _PHONE_RE.match(cleaned)
    if not match:
        raise ValidationError({"phone": [PHONE_FORMAT_ERROR]})
    return f"+237{match.group(1)}"


@transaction.atomic
def create_account(
    *,
    phone: str,
    password: str,
    first_name: str,
    last_name: str,
    role: str = Role.BUYER,
    email: str | None = None,
    business_name: str | None = None,
    locality: str = "",
) -> User:
    """Crée un compte et, pour un vendeur, son profil en attente de validation."""
    user = User.objects.create_user(
        phone=phone,
        password=password,
        first_name=first_name,
        last_name=last_name,
        role=role,
        email=email or None,
    )
    if role == Role.SELLER:
        SellerProfile.objects.create(
            user=user,
            business_name=business_name or user.full_name,
            locality=locality,
            type=SellerType.INDIVIDUAL,
        )
    return user


def get_or_create_seller_profile(user: User) -> SellerProfile:
    """Return the seller profile, creating a pending one if missing."""
    if user.role != Role.SELLER:
        raise ValidationError({"role": [_("Cette action est réservée aux vendeurs.")]})
    profile, _created = SellerProfile.objects.get_or_create(
        user=user,
        defaults={
            "business_name": user.full_name,
            "locality": "",
            "type": SellerType.INDIVIDUAL,
        },
    )
    return profile
