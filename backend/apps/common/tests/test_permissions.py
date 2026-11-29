import pytest
from rest_framework.test import APIRequestFactory

from apps.accounts.models import Role, SellerStatus
from apps.accounts.tests.factories import SellerProfileFactory, UserFactory
from apps.catalog.tests.factories import ProductFactory
from apps.common.permissions import (
    IsAdmin,
    IsApprovedSeller,
    IsBuyer,
    IsSeller,
    IsSellerOwnerOrReadOnly,
)

pytestmark = pytest.mark.django_db
factory = APIRequestFactory()


def _request(user, method="get"):
    request = getattr(factory, method)("/")
    request.user = user
    return request


@pytest.mark.parametrize(
    ("permission", "role", "expected"),
    [
        (IsBuyer, Role.BUYER, True),
        (IsBuyer, Role.SELLER, False),
        (IsSeller, Role.SELLER, True),
        (IsSeller, Role.ADMIN, False),
        (IsAdmin, Role.ADMIN, True),
        (IsAdmin, Role.BUYER, False),
    ],
)
def test_role_permissions(permission, role, expected):
    user = UserFactory(role=role)
    assert permission().has_permission(_request(user), None) is expected


def test_anonymous_is_refused(db):
    from django.contrib.auth.models import AnonymousUser

    for permission in (IsBuyer, IsSeller, IsAdmin, IsApprovedSeller):
        assert permission().has_permission(_request(AnonymousUser()), None) is False


@pytest.mark.parametrize(
    ("status", "expected"),
    [
        (SellerStatus.APPROVED, True),
        (SellerStatus.PENDING, False),
        (SellerStatus.REJECTED, False),
        (SellerStatus.SUSPENDED, False),
    ],
)
def test_approved_seller_depends_on_profile_status(status, expected):
    profile = SellerProfileFactory(status=status)
    assert IsApprovedSeller().has_permission(_request(profile.user), None) is expected


def test_seller_without_profile_is_not_approved():
    seller = UserFactory(role=Role.SELLER)
    assert IsApprovedSeller().has_permission(_request(seller), None) is False


def test_buyer_is_not_approved_seller():
    assert IsApprovedSeller().has_permission(_request(UserFactory()), None) is False


def test_owner_can_write_other_cannot():
    product = ProductFactory()
    other = SellerProfileFactory().user
    permission = IsSellerOwnerOrReadOnly()
    owner_request = _request(product.seller.user, "patch")
    other_request = _request(other, "patch")
    assert permission.has_object_permission(owner_request, None, product) is True
    assert permission.has_object_permission(other_request, None, product) is False
    assert permission.has_object_permission(_request(other, "get"), None, product) is True
