"""Tâche S1-03 : permissions par rôle (testées unitairement)."""

from types import SimpleNamespace

import pytest

from apps.accounts.tests.factories import SellerProfileFactory, UserFactory
from apps.common.choices import Role, SellerStatus
from apps.common.permissions import IsAdmin, IsApprovedSeller, IsBuyer, IsOwner, IsSeller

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


# ---------------------------------------------------------------------------
# IsOwner — propriété des objets (S2-12 : lignes de lecture et d'absence de
# propriétaire)
# ---------------------------------------------------------------------------
def _obj_request(user, method="PATCH"):
    return SimpleNamespace(user=user, method=method)


def test_is_owner_allows_safe_methods_on_any_object():
    """GET / HEAD / OPTIONS restent autorisés quelle que soit la propriété."""
    user = UserFactory()
    foreign = SimpleNamespace(user=UserFactory())

    assert IsOwner().has_object_permission(_obj_request(user, "GET"), None, foreign) is True


def test_is_owner_rejects_object_without_owner():
    """Un objet sans ``user`` ni ``seller`` n'est jamais modifiable."""
    user = UserFactory()
    orphan = SimpleNamespace()  # ni compte ni profil vendeur

    assert IsOwner().has_object_permission(_obj_request(user), None, orphan) is False


def test_is_owner_matches_account_owner():
    user = UserFactory()
    mine = SimpleNamespace(user=user)
    theirs = SimpleNamespace(user=UserFactory())

    assert IsOwner().has_object_permission(_obj_request(user), None, mine) is True
    assert IsOwner().has_object_permission(_obj_request(user), None, theirs) is False


def test_is_owner_matches_seller_profile_owner():
    """Un produit appartient à l'utilisateur via ``obj.seller.user``."""
    profile = SellerProfileFactory()
    product = SimpleNamespace(seller=profile)
    other_product = SimpleNamespace(seller=SellerProfileFactory())

    assert IsOwner().has_object_permission(_obj_request(profile.user), None, product) is True
    assert IsOwner().has_object_permission(_obj_request(profile.user), None, other_product) is False
