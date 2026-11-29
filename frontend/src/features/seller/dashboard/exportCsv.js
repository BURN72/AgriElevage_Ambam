import { formatFcfa } from "../../../lib/format";

function escapeCell(value) {
  const text = String(value ?? "");
  if (/[;"\n]/.test(text)) return `"${text.replace(/"/g, '""')}"`;
  return text;
}

function toCsv(rows) {
  return rows.map((row) => row.map(escapeCell).join(";")).join("\n");
}

// Builds a CSV of the current period (semicolon, French-friendly) and downloads it.
export function downloadDashboardCsv(dashboard) {
  const { period, seller, summary, sales, low_stock, stock_levels } = dashboard;
  const rows = [
    ["Section", "Libellé", "Valeur"],
    ["Vendeur", "Exploitation", seller?.farm_name ?? ""],
    ["Vendeur", "Nom", `${seller?.first_name ?? ""} ${seller?.last_name ?? ""}`.trim()],
    ["Vendeur", "Localité", seller?.location ?? ""],
    ["Résumé", "Période", period],
    ["Résumé", "Produits actifs", summary.active_products],
    ["Résumé", "Commandes", summary.orders_count],
    ["Résumé", "Revenus (FCFA)", summary.revenue],
    ...sales.by_product.map((row) => ["Ventes par produit", row.name, row.revenue]),
    ...sales.by_day.map((row) => ["Ventes par jour", row.day, row.revenue]),
    ...stock_levels.map((row) => ["Stock", row.name, row.quantity_available]),
    ...low_stock.map((row) => ["Stock bas", row.name, row.quantity_available]),
  ];
  const blob = new Blob([`\uFEFF${toCsv(rows)}`], { type: "text/csv;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `tableau-de-bord-${period}.csv`;
  link.click();
  URL.revokeObjectURL(url);
  return { fileName: link.download, rowCount: rows.length - 1, sampleRevenue: formatFcfa(summary.revenue) };
}
