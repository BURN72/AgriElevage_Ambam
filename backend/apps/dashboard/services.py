"""Seller dashboard services for Sprint 2.

Orders are not available yet, so sales and revenue use simulated values.
Low-stock data already comes from real products.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from io import StringIO

from django.db.models import Count

from apps.accounts import services as account_services
from apps.accounts.models import SellerProfile
from apps.catalog.models import Product
from apps.notifications.models import Notification, NotificationChannel

LOW_STOCK_THRESHOLD = 5


@dataclass(frozen=True)
class SalesSnapshot:
    orders_count: int
    revenue: int
    by_day: list[dict]
    by_product: list[dict]


def _simulated_sales(period: str) -> SalesSnapshot:
    if period == "7d":
        return SalesSnapshot(
            orders_count=8,
            revenue=45000,
            by_day=[
                {"day": "Lun", "orders": 1, "revenue": 5000},
                {"day": "Mar", "orders": 1, "revenue": 6000},
                {"day": "Mer", "orders": 0, "revenue": 0},
                {"day": "Jeu", "orders": 2, "revenue": 12000},
                {"day": "Ven", "orders": 1, "revenue": 7000},
                {"day": "Sam", "orders": 2, "revenue": 10000},
                {"day": "Dim", "orders": 1, "revenue": 5000},
            ],
            by_product=[],
        )
    if period == "90d":
        return SalesSnapshot(
            orders_count=67,
            revenue=338000,
            by_day=[
                {"day": "S1", "orders": 14, "revenue": 71000},
                {"day": "S2", "orders": 18, "revenue": 91000},
                {"day": "S3", "orders": 15, "revenue": 76000},
                {"day": "S4", "orders": 20, "revenue": 100000},
            ],
            by_product=[],
        )
    return SalesSnapshot(
        orders_count=34,
        revenue=186000,
        by_day=[
            {"day": "S1", "orders": 6, "revenue": 32000},
            {"day": "S2", "orders": 8, "revenue": 41000},
            {"day": "S3", "orders": 9, "revenue": 47000},
            {"day": "S4", "orders": 11, "revenue": 66000},
        ],
        by_product=[],
    )


def get_seller_profile(user) -> SellerProfile:
    return account_services.get_or_create_seller_profile(user)


def get_low_stock_items(profile: SellerProfile, threshold: int = LOW_STOCK_THRESHOLD) -> list[dict]:
    queryset = (
        Product.objects.filter(
            seller=profile,
            is_active=True,
            is_hidden=False,
            quantity_available__lte=threshold,
        )
        .select_related("category")
        .order_by("quantity_available", "name")
    )
    return [
        {
            "product_id": item.id,
            "name": item.name,
            "unit": item.unit,
            "quantity_available": item.quantity_available,
            "threshold": threshold,
            "category": item.category.name,
        }
        for item in queryset
    ]


def _top_products(profile: SellerProfile, period: str) -> list[dict]:
    # Simulated ranking based on the seller's active products.
    base_amount = {"7d": 3000, "30d": 12000, "90d": 23000}[period]
    products = (
        Product.objects.filter(seller=profile, is_active=True, is_hidden=False)
        .order_by("-updated_at", "-id")
        .only("id", "name")
    )[:5]
    rows = []
    for index, product in enumerate(products, start=1):
        multiplier = max(1, 6 - index)
        rows.append(
            {
                "product_id": product.id,
                "name": product.name,
                "orders": multiplier * (1 if period == "7d" else 2),
                "revenue": base_amount + (multiplier * 2500),
            }
        )
    return rows


def get_dashboard_summary(user, period: str) -> dict:
    profile = get_seller_profile(user)
    active_products = Product.objects.filter(
        seller=profile,
        is_active=True,
        is_hidden=False,
    ).count()
    sales = _simulated_sales(period)
    return {
        "period": period,
        "seller": {
            "id": profile.id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "business_name": profile.business_name,
            "location": profile.locality,
        },
        "summary": {
            "active_products": active_products,
            "orders_count": sales.orders_count,
            "revenue": sales.revenue,
        },
    }


def get_sales_breakdown(user, period: str) -> dict:
    profile = get_seller_profile(user)
    sales = _simulated_sales(period)
    return {
        "period": period,
        "sales": {
            "by_day": sales.by_day,
            "by_product": _top_products(profile, period),
        },
        "meta": {
            "simulated": True,
            "notes": "Données simulées du sprint 2 ; branchées sur les commandes au sprint 3.",
        },
    }


def get_low_stock_alerts(user, threshold: int = LOW_STOCK_THRESHOLD) -> dict:
    profile = get_seller_profile(user)
    items = get_low_stock_items(profile, threshold=threshold)
    created = sync_low_stock_notifications(user, items)
    return {
        "threshold": threshold,
        "count": len(items),
        "items": items,
        "notifications_created": created,
        "message": (
            "Stock bas détecté sur certains produits."
            if items
            else "Aucun produit en stock bas pour le moment."
        ),
    }


def build_sales_export_csv(user, period: str) -> str:
    summary_data = get_dashboard_summary(user, period)
    sales_data = get_sales_breakdown(user, period)
    low_stock = get_low_stock_alerts(user)

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["section", "label", "value"])
    writer.writerow(["Résumé", "Période", period])
    writer.writerow(["Résumé", "Produits actifs", summary_data["summary"]["active_products"]])
    writer.writerow(["Résumé", "Commandes", summary_data["summary"]["orders_count"]])
    writer.writerow(["Résumé", "Revenus (FCFA)", summary_data["summary"]["revenue"]])

    for row in sales_data["sales"]["by_product"]:
        writer.writerow(["Ventes par produit", row["name"], row["revenue"]])
    for row in sales_data["sales"]["by_day"]:
        writer.writerow(["Ventes par période", row["day"], row["revenue"]])
    for row in low_stock["items"]:
        writer.writerow(["Stock bas", row["name"], row["quantity_available"]])
    return output.getvalue()


def count_products_for_stats() -> dict:
    """Internal utility used by tests or future admin stats."""
    rows = Product.objects.values("seller_id").annotate(total=Count("id"))
    return {row["seller_id"]: row["total"] for row in rows}


def sync_low_stock_notifications(user, items: list[dict]) -> int:
    """Create one unread in-app notification per low-stock product if missing."""
    created = 0
    for item in items:
        notification_type = f"low_stock:{item['product_id']}"
        _, was_created = Notification.objects.get_or_create(
            user=user,
            notification_type=notification_type,
            is_read=False,
            defaults={
                "channel": NotificationChannel.IN_APP,
                "message": (
                    f"Stock bas pour {item['name']} : "
                    f"{item['quantity_available']} {item['unit']} restant(s)."
                ),
                "details": item,
            },
        )
        if was_created:
            created += 1
    return created
