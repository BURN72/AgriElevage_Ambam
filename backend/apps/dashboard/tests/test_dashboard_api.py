import pytest
from django.urls import reverse

from apps.accounts.models import Role
from apps.accounts.tests.factories import UserFactory
from apps.catalog.tests.factories import ProductFactory
from apps.notifications.models import Notification


def auth_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.mark.django_db
class TestDashboardPermissions:
    @pytest.mark.parametrize(
        "route_name",
        [
            "seller-dashboard-summary",
            "seller-dashboard-sales",
            "seller-dashboard-low-stock",
            "seller-dashboard-export",
        ],
    )
    def test_authentication_is_required(self, api_client, route_name):
        response = api_client.get(reverse(route_name))
        assert response.status_code == 401
        assert response.data["error"]["code"] == "not_authenticated"

    @pytest.mark.parametrize(
        "route_name",
        [
            "seller-dashboard-summary",
            "seller-dashboard-sales",
            "seller-dashboard-low-stock",
            "seller-dashboard-export",
        ],
    )
    def test_buyer_is_forbidden(self, api_client, route_name):
        response = auth_client(api_client, UserFactory(role=Role.BUYER)).get(reverse(route_name))
        assert response.status_code == 403
        assert response.data["error"]["code"] == "permission_denied"

    def test_admin_is_forbidden(self, api_client):
        response = auth_client(api_client, UserFactory(role=Role.ADMIN)).get(
            reverse("seller-dashboard-summary")
        )
        assert response.status_code == 403


@pytest.mark.django_db
class TestDashboardSummary:
    def test_summary_returns_active_products_and_simulated_sales(self, api_client):
        p1 = ProductFactory(quantity_available=4, is_active=True, is_hidden=False)
        ProductFactory(seller=p1.seller, quantity_available=15, is_active=True, is_hidden=False)
        ProductFactory(seller=p1.seller, quantity_available=2, is_active=False, is_hidden=False)
        ProductFactory(seller=p1.seller, quantity_available=3, is_active=True, is_hidden=True)

        response = auth_client(api_client, p1.seller.user).get(reverse("seller-dashboard-summary"))
        assert response.status_code == 200
        assert response.data["period"] == "30d"
        assert response.data["summary"]["active_products"] == 2
        assert response.data["summary"]["orders_count"] == 34
        assert response.data["summary"]["revenue"] == 186000

    @pytest.mark.parametrize("period,expected", [("7d", 8), ("30d", 34), ("90d", 67)])
    def test_summary_period_changes_orders_count(self, api_client, period, expected):
        product = ProductFactory()
        response = auth_client(api_client, product.seller.user).get(
            reverse("seller-dashboard-summary"),
            {"period": period},
        )
        assert response.status_code == 200
        assert response.data["summary"]["orders_count"] == expected

    def test_summary_rejects_unknown_period(self, api_client):
        product = ProductFactory()
        response = auth_client(api_client, product.seller.user).get(
            reverse("seller-dashboard-summary"),
            {"period": "365d"},
        )
        assert response.status_code == 400
        assert response.data["error"]["code"] == "validation_error"


@pytest.mark.django_db
class TestDashboardSales:
    def test_sales_contains_product_and_period_data(self, api_client):
        first = ProductFactory(name="Manioc")
        ProductFactory(seller=first.seller, name="Plantain")

        response = auth_client(api_client, first.seller.user).get(
            reverse("seller-dashboard-sales"),
            {"period": "7d"},
        )
        assert response.status_code == 200
        assert response.data["period"] == "7d"
        assert len(response.data["sales"]["by_day"]) == 7
        assert len(response.data["sales"]["by_product"]) == 2
        assert response.data["meta"]["simulated"] is True

    def test_sales_empty_products_is_allowed(self, api_client):
        seller = UserFactory(role=Role.SELLER)
        response = auth_client(api_client, seller).get(reverse("seller-dashboard-sales"))
        assert response.status_code == 200
        assert response.data["sales"]["by_product"] == []


@pytest.mark.django_db
class TestDashboardLowStock:
    def test_low_stock_lists_only_items_below_threshold(self, api_client):
        p1 = ProductFactory(quantity_available=5, is_active=True, is_hidden=False, name="Tomate")
        ProductFactory(
            seller=p1.seller, quantity_available=1, is_active=True, is_hidden=False, name="Poivron"
        )
        ProductFactory(seller=p1.seller, quantity_available=8, is_active=True, is_hidden=False)
        ProductFactory(seller=p1.seller, quantity_available=2, is_active=False, is_hidden=False)
        ProductFactory(seller=p1.seller, quantity_available=2, is_active=True, is_hidden=True)

        response = auth_client(api_client, p1.seller.user).get(
            reverse("seller-dashboard-low-stock")
        )
        assert response.status_code == 200
        assert response.data["threshold"] == 5
        assert response.data["count"] == 2
        assert response.data["notifications_created"] == 2
        names = [item["name"] for item in response.data["items"]]
        assert names == ["Poivron", "Tomate"]
        assert Notification.objects.filter(user=p1.seller.user).count() == 2

    def test_low_stock_notifications_are_idempotent_for_unread_alerts(self, api_client):
        product = ProductFactory(quantity_available=2, name="Tomate")
        client = auth_client(api_client, product.seller.user)
        first = client.get(reverse("seller-dashboard-low-stock"))
        second = client.get(reverse("seller-dashboard-low-stock"))
        assert first.data["notifications_created"] == 1
        assert second.data["notifications_created"] == 0
        assert Notification.objects.filter(user=product.seller.user).count() == 1

    def test_low_stock_message_when_empty(self, api_client):
        product = ProductFactory(quantity_available=30)
        response = auth_client(api_client, product.seller.user).get(
            reverse("seller-dashboard-low-stock")
        )
        assert response.status_code == 200
        assert response.data["count"] == 0
        assert response.data["notifications_created"] == 0


@pytest.mark.django_db
class TestDashboardExport:
    def test_export_csv_download(self, api_client):
        product = ProductFactory(name="Concombre", quantity_available=3)
        response = auth_client(api_client, product.seller.user).get(
            reverse("seller-dashboard-export"),
            {"period": "30d", "file_format": "csv"},
        )
        assert response.status_code == 200
        assert response["Content-Type"].startswith("text/csv")
        assert 'attachment; filename="dashboard-30d.csv"' in response["Content-Disposition"]
        body = response.content.decode("utf-8")
        assert "Résumé,Commandes,34" in body
        assert "Stock bas,Concombre,3" in body

    def test_export_pdf_not_implemented_yet(self, api_client):
        product = ProductFactory()
        response = auth_client(api_client, product.seller.user).get(
            reverse("seller-dashboard-export"),
            {"file_format": "pdf"},
        )
        assert response.status_code == 501
        assert response.data["error"]["code"] == "not_implemented"
