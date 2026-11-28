"""Tâche S1-03 : permissions par rôle (testées unitairement)."""

from types import SimpleNamespace

import pytest

from apps.accounts.tests.factories import SellerProfileFactory, UserFactory
from apps.common.choices import Role, SellerStatus
from apps.common.permissions import IsAdmin, IsApprovedSeller, IsBuyer, IsSeller

pytestmark = pytest.mark.django_db


def _request(user):
    return SimpleNamespace(user=user)


@pytest.mark.parametrize(
    ("permission_cls", "role", "expected"),
    [
        (IsAdmin, Role.ADMIN, True),
        (IsAdmin, Role.BUYER, False),
        (IsAdmin, Role.SELLER, False),
        (IsSeller, Role.SELLER, True),
        (IsSeller, Role.BUYER, False),
        (IsSeller, Role.ADMIN, False),
        (IsBuyer, Role.BUYER, True),
        (IsBuyer, Role.SELLER, False),
        (IsApprovedSeller, Role.BUYER, False),
        (IsApprovedSeller, Role.SELLER, False),  # vendeur sans profil
    ],
)
def test_role_permissions(permission_cls, role, expected):
    user = UserFactory(role=role)
    assert permission_cls().has_permission(_request(user), None) is expected


@pytest.mark.parametrize(
    ("status", "expected"),
    [
        (SellerStatus.APPROVED, True),
        (SellerStatus.PENDING, False),
        (SellerStatus.REJECTED, False),
        (SellerStatus.SUSPENDED, False),
    ],
)
def test_approved_seller_permission_depends_on_profile_status(status, expected):
    profile = SellerProfileFactory(status=status)
    assert IsApprovedSeller().has_permission(_request(profile.user), None) is expected


def test_anonymous_is_never_allowed():
    anonymous = SimpleNamespace(user=SimpleNamespace(is_authenticated=False))
    for permission_cls in (IsAdmin, IsSeller, IsApprovedSeller, IsBuyer):
        assert permission_cls().has_permission(anonymous, None) is False
