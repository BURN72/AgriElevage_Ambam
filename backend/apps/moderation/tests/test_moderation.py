"""Tâches S2-04, S2-05 et S2-06 : validation des vendeurs, signalements, audit."""

import pytest

from apps.accounts.tests.factories import SellerProfileFactory, UserFactory
from apps.catalog.tests.factories import ProductFactory
from apps.common.choices import Role, SellerStatus

from ..models import AuditLog, Report

pytestmark = pytest.mark.django_db

ADMINS_URL = "/api/v1/admin/sellers/"
REPORTS_URL = "/api/v1/reports/"
AUDIT_URL = "/api/v1/admin/audit-log/"


@pytest.fixture
def admin_user():
    return UserFactory(role=Role.ADMIN)


@pytest.fixture
def admin_client(client_for, admin_user):
    return client_for(admin_user)


# ---------------------------------------------------------------------------
# S2-04 — Validation des vendeurs et modération des annonces
# ---------------------------------------------------------------------------
def test_seller_list_requires_admin(api_client, client_for):
    assert api_client.get(ADMINS_URL).status_code == 401

    buyer_client = client_for(UserFactory(role=Role.BUYER))
    assert buyer_client.get(ADMINS_URL).status_code == 403
    assert buyer_client.post(f"{ADMINS_URL}1/approve/").status_code == 403


def test_admin_lists_sellers_by_status(admin_client):
    SellerProfileFactory(business_name="Ferme OK", status=SellerStatus.APPROVED)
    SellerProfileFactory(business_name="Ferme KO", status=SellerStatus.PENDING)

    response = admin_client.get(ADMINS_URL, {"status": "pending"})

    assert response.status_code == 200
    assert response.data["count"] == 1
    result = response.data["results"][0]
    assert result["business_name"] == "Ferme KO"
    assert "products_count" in result


def test_approve_seller_changes_status_and_writes_audit_log(admin_client, admin_user):
    profile = SellerProfileFactory(status=SellerStatus.PENDING)

    response = admin_client.post(f"{ADMINS_URL}{profile.id}/approve/")

    assert response.status_code == 200
    assert response.data["status"] == SellerStatus.APPROVED
    profile.refresh_from_db()
    assert profile.is_approved
    assert profile.validated_at is not None

    log = AuditLog.objects.get(action="seller.approve")
    assert log.actor == admin_user
    assert log.target == f"seller:{profile.id}"


def test_approving_twice_is_rejected(admin_client):
    profile = SellerProfileFactory(status=SellerStatus.APPROVED)

    response = admin_client.post(f"{ADMINS_URL}{profile.id}/approve/")

    assert response.status_code == 400
    assert response.data["error"]["code"] == "validation_error"


def test_rejected_seller_still_cannot_publish(admin_client, client_for, api_client):
    profile = SellerProfileFactory(status=SellerStatus.PENDING)
    admin_client.post(f"{ADMINS_URL}{profile.id}/reject/")

    profile.refresh_from_db()
    assert profile.status == SellerStatus.REJECTED

    seller_client = client_for(profile.user)
    response = seller_client.post(
        "/api/v1/products/",
        {"category": ProductFactory().category.id, "name": "Poulet", "price": 2000},
        format="json",
    )
    assert response.status_code == 403


def test_approved_seller_can_publish(admin_client, client_for):
    profile = SellerProfileFactory(status=SellerStatus.PENDING)
    category = ProductFactory().category
    admin_client.post(f"{ADMINS_URL}{profile.id}/approve/")

    seller_client = client_for(profile.user)
    response = seller_client.post(
        "/api/v1/products/",
        {
            "category": category.id,
            "name": "Poulet bicyclette",
            "price": 2000,
            "unit": "piece",
            "quantity_available": 4,
        },
        format="json",
    )
    assert response.status_code == 201


def test_suspend_seller_hides_all_his_products(admin_client):
    profile = SellerProfileFactory(status=SellerStatus.APPROVED)
    ProductFactory(seller=profile)
    ProductFactory(seller=profile)

    response = admin_client.post(f"{ADMINS_URL}{profile.id}/suspend/")

    assert response.status_code == 200
    profile.refresh_from_db()
    assert profile.status == SellerStatus.SUSPENDED
    assert not profile.products.filter(is_hidden=False).exists()
    log = AuditLog.objects.get(action="seller.suspend")
    assert log.details["hidden_products"] == 2


def test_moderate_product_hides_it_from_catalogue(admin_client):
    product = ProductFactory()

    response = admin_client.patch(
        f"/api/v1/admin/products/{product.id}/moderate/", {"is_hidden": True}, format="json"
    )

    assert response.status_code == 200
    assert response.data["is_hidden"] is True
    assert admin_client.get(f"/api/v1/products/{product.id}/").status_code == 404
    assert admin_client.get("/api/v1/products/").data["count"] == 0

    restore = admin_client.patch(
        f"/api/v1/admin/products/{product.id}/moderate/", {"is_hidden": False}, format="json"
    )
    assert restore.status_code == 200
    assert admin_client.get(f"/api/v1/products/{product.id}/").status_code == 200


def test_moderating_same_state_twice_is_rejected(admin_client):
    product = ProductFactory(is_hidden=True)

    response = admin_client.patch(
        f"/api/v1/admin/products/{product.id}/moderate/", {"is_hidden": True}, format="json"
    )

    assert response.status_code == 400
    assert not AuditLog.objects.filter(action="product.hide").exists()


def test_admin_actions_on_unknown_objects_return_404(admin_client):
    assert admin_client.post(f"{ADMINS_URL}999999/approve/").status_code == 404
    assert admin_client.post(f"{ADMINS_URL}999999/reject/").status_code == 404
    assert admin_client.post(f"{ADMINS_URL}999999/suspend/").status_code == 404
    assert (
        admin_client.patch(
            "/api/v1/admin/products/999999/moderate/", {"is_hidden": True}, format="json"
        ).status_code
        == 404
    )
    assert (
        admin_client.post(
            "/api/v1/admin/reports/999999/resolve/",
            {"resolution": "Rien à clore."},
            format="json",
        ).status_code
        == 404
    )
    # Le format d'erreur uniforme est conservé sur ces 404.
    response = admin_client.post(f"{ADMINS_URL}999999/approve/")
    assert response.data["error"]["code"] == "not_found"


# ---------------------------------------------------------------------------
# S2-05 — Signalements et litiges
# ---------------------------------------------------------------------------
def test_authenticated_user_can_report_a_product(client_for):
    client = client_for(UserFactory(role=Role.BUYER))
    product = ProductFactory()

    response = client.post(
        REPORTS_URL,
        {
            "target_type": "product",
            "product": product.id,
            "reason": "L'article ne correspond pas à la photo.",
        },
        format="json",
    )

    assert response.status_code == 201
    assert response.data["status"] == Report.Status.OPEN


def test_report_requires_authentication(api_client):
    product = ProductFactory()
    response = api_client.post(
        REPORTS_URL,
        {"target_type": "product", "product": product.id, "reason": "Motif suffisamment long ici."},
        format="json",
    )
    assert response.status_code == 401


def test_report_validates_target_and_reason(client_for):
    client = client_for(UserFactory(role=Role.BUYER))
    product = ProductFactory()
    payload = {"target_type": "product", "reason": "Motif suffisamment long ici."}

    missing_target = client.post(REPORTS_URL, payload, format="json")
    assert missing_target.status_code == 400
    assert "product" in missing_target.data["error"]["details"]

    too_short = client.post(
        REPORTS_URL, {**payload, "product": product.id, "reason": "court"}, format="json"
    )
    assert too_short.status_code == 400
    assert "reason" in too_short.data["error"]["details"]

    both_targets = client.post(
        REPORTS_URL,
        {**payload, "product": product.id, "seller": product.seller.id},
        format="json",
    )
    assert both_targets.status_code == 400


def test_authenticated_user_can_report_a_seller(client_for):
    client = client_for(UserFactory(role=Role.BUYER))
    seller = SellerProfileFactory()

    response = client.post(
        REPORTS_URL,
        {
            "target_type": "seller",
            "seller": seller.id,
            "reason": "Vendeur qui livre toujours en retard.",
        },
        format="json",
    )

    assert response.status_code == 201
    assert response.data["status"] == Report.Status.OPEN


def test_report_seller_requires_seller_field(client_for):
    client = client_for(UserFactory(role=Role.BUYER))
    product = ProductFactory()

    # Cible « vendeur » sans champ seller.
    missing_seller = client.post(
        REPORTS_URL,
        {"target_type": "seller", "reason": "Motif suffisamment long ici."},
        format="json",
    )
    assert missing_seller.status_code == 400
    assert "seller" in missing_seller.data["error"]["details"]

    # Cible « vendeur » mais produit aussi renseigné : une seule cible à la fois.
    wrong_target = client.post(
        REPORTS_URL,
        {
            "target_type": "seller",
            "seller": product.seller.id,
            "product": product.id,
            "reason": "Motif suffisamment long ici.",
        },
        format="json",
    )
    assert wrong_target.status_code == 400
    assert "product" in wrong_target.data["error"]["details"]


def test_create_report_service_checks_target_integrity():
    """Contrat du service : la cible et le motif doivent être cohérents."""
    from rest_framework.exceptions import ValidationError

    from ..services import create_report

    author = UserFactory(role=Role.BUYER)

    with pytest.raises(ValidationError):
        create_report(author=author, target_type="product", reason="Motif valide ici.")
    with pytest.raises(ValidationError):
        create_report(author=author, target_type="seller", reason="Motif valide ici.")


def test_admin_lists_and_resolves_report(admin_client):
    product = ProductFactory()
    buyer = UserFactory(role=Role.BUYER)
    Report.objects.create(
        author=buyer, target_type="product", product=product, reason="Photo trompeuse"
    )

    listing = admin_client.get("/api/v1/admin/reports/", {"status": "open"})
    assert listing.status_code == 200
    assert listing.data["count"] == 1

    resolved = admin_client.post(
        f"/api/v1/admin/reports/{Report.objects.first().id}/resolve/",
        {"resolution": "Annonce masquée et vendeur prévenu."},
        format="json",
    )
    assert resolved.status_code == 200
    assert resolved.data["status"] == Report.Status.RESOLVED
    assert AuditLog.objects.filter(action="report.resolve").exists()

    again = admin_client.post(
        f"/api/v1/admin/reports/{Report.objects.first().id}/resolve/",
        {"resolution": "Annonce masquée et vendeur prévenu."},
        format="json",
    )
    assert again.status_code == 400


# ---------------------------------------------------------------------------
# S2-06 — Journal d'audit
# ---------------------------------------------------------------------------
def test_audit_log_is_admin_only(admin_client, client_for):
    AuditLog.objects.create(action="seller.approve", target="seller:1")

    buyer_client = client_for(UserFactory(role=Role.BUYER))
    assert buyer_client.get(AUDIT_URL).status_code == 403
    assert admin_client.get(AUDIT_URL).status_code == 200


def test_audit_log_is_filterable_and_shows_actor(admin_client, admin_user):
    AuditLog.objects.create(actor=admin_user, action="seller.approve", target="seller:1")
    AuditLog.objects.create(actor=admin_user, action="report.resolve", target="report:9")

    response = admin_client.get(AUDIT_URL, {"action": "seller.approve"})

    assert response.status_code == 200
    assert response.data["count"] == 1
    entry = response.data["results"][0]
    assert entry["action"] == "seller.approve"
    assert entry["actor"]["id"] == admin_user.id
