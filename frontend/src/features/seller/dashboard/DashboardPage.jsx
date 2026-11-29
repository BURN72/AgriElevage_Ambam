import { useState } from "react";
import { Link } from "react-router-dom";
import { Button, buttonClasses } from "../../../components/ui/Button";
import { Field } from "../../../components/ui/Field";
import { PageHeader } from "../../../components/ui/PageHeader";
import { Badge } from "../../../components/ui/Badge";
import { EmptyState, ErrorState, Loading } from "../../../components/ui/States";
import { formatFcfa, unitLabel } from "../../../lib/format";
import { getErrorMessage } from "../../../lib/errors";
import { SalesByDayChart, SalesByProductChart, StockLevelChart } from "./DashboardCharts";
import { downloadDashboardCsv } from "./exportCsv";
import { PERIODS } from "./mockDashboardData";
import { useDashboard } from "./useDashboard";

function SummaryCards({ summary }) {
  return (
    <ul className="grid grid-cols-2 gap-3">
      <li className="rounded-card bg-surface p-4 shadow-card">
        <p className="text-sm text-ink-muted">Produits actifs</p>
        <p className="text-3xl font-bold text-primary-dark">{summary.active_products}</p>
      </li>
      <li className="rounded-card bg-surface p-4 shadow-card">
        <p className="text-sm text-ink-muted">Commandes</p>
        <p className="text-3xl font-bold text-primary-dark">{summary.orders_count}</p>
      </li>
      <li className="col-span-2 rounded-card bg-primary-50 p-4 shadow-card">
        <p className="text-sm text-primary-dark">Revenus de la période</p>
        <p className="text-3xl font-bold text-primary-dark">{formatFcfa(summary.revenue)}</p>
      </li>
    </ul>
  );
}

function LowStockAlert({ items }) {
  if (!items.length) {
    return (
      <section className="rounded-card bg-surface p-4 shadow-card">
        <h2 className="text-xl font-bold">Stock bas</h2>
        <p className="mt-2 text-ink-muted">Aucun produit sous le seuil pour le moment.</p>
      </section>
    );
  }
  return (
    <section className="rounded-card border border-warning bg-warning-50 p-4">
      <div className="mb-3 flex flex-wrap items-center gap-2">
        <h2 className="text-xl font-bold text-warning">Stock bas</h2>
        <Badge tone="warning">{items.length}</Badge>
      </div>
      <ul className="flex flex-col gap-2">
        {items.map((item) => (
          <li key={item.product_id} className="flex items-center justify-between gap-2">
            <span>
              <span className="font-semibold">{item.name}</span>
              <span className="text-ink-muted"> — reste {item.quantity_available} {unitLabel(item.unit)}</span>
            </span>
            <Badge tone="danger">Stock bas</Badge>
          </li>
        ))}
      </ul>
      <Link to="/vendeur/produits" className={`${buttonClasses("secondary")} mt-4`}>
        Voir mes produits
      </Link>
    </section>
  );
}

export default function DashboardPage() {
  const [period, setPeriod] = useState("7d");
  const dashboard = useDashboard(period);
  const hasSales = (dashboard.data?.sales.by_product.length ?? 0) > 0;

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        title="Tableau de bord"
        action={
          <div className="min-w-40">
            <Field label="Période" as="select" value={period} onChange={(event) => setPeriod(event.target.value)}>
              {PERIODS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </Field>
          </div>
        }
      />

      <p className="rounded-control bg-info-50 p-3 text-sm text-info" role="note">
        Données de démonstration (Sprint 2) pour le vendeur enregistré ci-dessous. Elles seront remplacées
        par les vraies ventes au Sprint 3.
      </p>

      {dashboard.isPending && <Loading label="Chargement du tableau de bord…" />}
      {dashboard.isError && <ErrorState message={getErrorMessage(dashboard.error)} onRetry={() => dashboard.refetch()} />}

      {dashboard.data && (
        <>
          <section className="rounded-card bg-surface p-4 shadow-card" aria-label="Vendeur">
            <p className="text-sm text-ink-muted">Exploitation</p>
            <p className="text-xl font-bold">{dashboard.data.seller.farm_name}</p>
            <p className="text-ink-muted">
              {dashboard.data.seller.first_name} {dashboard.data.seller.last_name} · {dashboard.data.seller.location}
            </p>
          </section>
          <SummaryCards summary={dashboard.data.summary} />
          <LowStockAlert items={dashboard.data.low_stock} />

          {!hasSales ? (
            <EmptyState message="Aucune vente sur cette période." />
          ) : (
            <>
              <SalesByProductChart data={dashboard.data.sales.by_product} />
              <SalesByDayChart data={dashboard.data.sales.by_day} />
            </>
          )}

          <StockLevelChart data={dashboard.data.stock_levels} />

          <Button variant="secondary" onClick={() => downloadDashboardCsv(dashboard.data)}>
            Exporter en CSV
          </Button>
        </>
      )}
    </div>
  );
}
