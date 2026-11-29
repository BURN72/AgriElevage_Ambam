// Simulated seller dashboard data for Sprint 2 (S2-07, S2-08).
// Owned by the demo seller Pascal Ondoua / Ferme Ondoua (see features/auth/demoSeller.js).
// Replaced by real API calls in S3-12. Shape matches docs/03-architecture.md
// (GET /seller/dashboard/summary/, /sales/, /low-stock/).

import { DEMO_SELLER_PROFILE, DEMO_SELLER_USER } from "../../auth/demoSeller";

export const PERIODS = [
  { value: "7d", label: "7 jours" },
  { value: "30d", label: "30 jours" },
  { value: "90d", label: "3 mois" },
];

export const LOW_STOCK_THRESHOLD = 5;

const DAY_LABELS = ["lun", "mar", "mer", "jeu", "ven", "sam", "dim"];

function buildDaily(totalRevenue, days) {
  const weights = [0.12, 0.14, 0.1, 0.16, 0.18, 0.15, 0.15];
  const cycle = days <= 7 ? days : 7;
  return Array.from({ length: days }, (_, index) => {
    const weight = weights[index % cycle];
    const revenue = Math.round((totalRevenue * weight) / (days / cycle));
    return {
      day: days <= 7 ? DAY_LABELS[index] : `J${index + 1}`,
      revenue,
      orders: Math.max(0, Math.round(revenue / 3500)),
    };
  });
}

const BY_PERIOD = {
  "7d": {
    summary: { active_products: 12, orders_count: 8, revenue: 45_000 },
    by_product: [
      { product_id: 1, name: "Plantain", revenue: 18_000, quantity_sold: 7 },
      { product_id: 2, name: "Poulet", revenue: 12_500, quantity_sold: 4 },
      { product_id: 3, name: "Manioc", revenue: 7_500, quantity_sold: 3 },
      { product_id: 4, name: "Tomate", revenue: 7_000, quantity_sold: 5 },
    ],
    by_day: buildDaily(45_000, 7),
  },
  "30d": {
    summary: { active_products: 12, orders_count: 34, revenue: 186_000 },
    by_product: [
      { product_id: 1, name: "Plantain", revenue: 72_000, quantity_sold: 28 },
      { product_id: 2, name: "Poulet", revenue: 54_000, quantity_sold: 18 },
      { product_id: 3, name: "Manioc", revenue: 36_000, quantity_sold: 14 },
      { product_id: 4, name: "Tomate", revenue: 24_000, quantity_sold: 20 },
    ],
    by_day: [
      { day: "lun", revenue: 24_000, orders: 5 },
      { day: "mar", revenue: 28_000, orders: 6 },
      { day: "mer", revenue: 22_000, orders: 4 },
      { day: "jeu", revenue: 31_000, orders: 6 },
      { day: "ven", revenue: 35_000, orders: 7 },
      { day: "sam", revenue: 26_000, orders: 4 },
      { day: "dim", revenue: 20_000, orders: 2 },
    ],
  },
  "90d": {
    summary: { active_products: 14, orders_count: 91, revenue: 512_000 },
    by_product: [
      { product_id: 1, name: "Plantain", revenue: 198_000, quantity_sold: 76 },
      { product_id: 2, name: "Poulet", revenue: 145_000, quantity_sold: 48 },
      { product_id: 3, name: "Manioc", revenue: 98_000, quantity_sold: 40 },
      { product_id: 4, name: "Tomate", revenue: 71_000, quantity_sold: 55 },
    ],
    by_day: [
      { day: "M-2", revenue: 148_000, orders: 28 },
      { day: "M-1", revenue: 172_000, orders: 31 },
      { day: "Mois", revenue: 192_000, orders: 32 },
    ],
  },
};

// Stock levels are independent of the selected period.
export const STOCK_LEVELS = [
  { product_id: 1, name: "Plantain", quantity_available: 40, unit: "piece" },
  { product_id: 2, name: "Poulet", quantity_available: 12, unit: "piece" },
  { product_id: 3, name: "Manioc", quantity_available: 3, unit: "lot" },
  { product_id: 4, name: "Tomate", quantity_available: 5, unit: "kg" },
  { product_id: 5, name: "Banane douce", quantity_available: 22, unit: "kg" },
];

export function getMockDashboard(period = "7d") {
  const key = BY_PERIOD[period] ? period : "7d";
  const data = BY_PERIOD[key];
  const low_stock = STOCK_LEVELS.filter((item) => item.quantity_available <= LOW_STOCK_THRESHOLD).map((item) => ({
    ...item,
    threshold: LOW_STOCK_THRESHOLD,
  }));
  return {
    period: key,
    seller: {
      id: DEMO_SELLER_USER.id,
      first_name: DEMO_SELLER_USER.first_name,
      last_name: DEMO_SELLER_USER.last_name,
      farm_name: DEMO_SELLER_PROFILE.farm_name,
      location: DEMO_SELLER_PROFILE.location,
      seller_type: DEMO_SELLER_PROFILE.seller_type,
      status: DEMO_SELLER_PROFILE.status,
    },
    summary: data.summary,
    sales: { by_product: data.by_product, by_day: data.by_day },
    low_stock,
    stock_levels: STOCK_LEVELS,
  };
}
