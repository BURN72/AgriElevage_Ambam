import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { formatFcfa, unitLabel } from "../../../lib/format";
import { LOW_STOCK_THRESHOLD } from "./mockDashboardData";

const CHART_HEIGHT = 220;
const PRIMARY = "#1f5c3a";
const DANGER = "#b91c1c";
const MUTED = "#4b5563";

function ChartFrame({ title, children, table }) {
  return (
    <section className="rounded-card bg-surface p-4 shadow-card">
      <h2 className="mb-3 text-xl font-bold">{title}</h2>
      <div className="h-[220px] w-full" aria-hidden="true">
        {children}
      </div>
      <div className="sr-only">
        <table>
          <caption>{title}</caption>
          <thead>
            <tr>
              {table.headers.map((header) => (
                <th key={header} scope="col">
                  {header}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {table.rows.map((row) => (
              <tr key={row[0]}>
                {row.map((cell) => (
                  <td key={`${row[0]}-${cell}`}>{cell}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function moneyTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="rounded-control border border-line bg-surface px-3 py-2 text-sm shadow-card">
      <p className="font-semibold">{label}</p>
      <p>{formatFcfa(payload[0].value)}</p>
    </div>
  );
}

export function SalesByProductChart({ data }) {
  if (!data.length) {
    return <p className="text-ink-muted">Aucune vente sur cette période.</p>;
  }
  return (
    <ChartFrame
      title="Ventes par produit"
      table={{
        headers: ["Produit", "Revenus"],
        rows: data.map((row) => [row.name, formatFcfa(row.revenue)]),
      }}
    >
      <ResponsiveContainer width="100%" height={CHART_HEIGHT}>
        <BarChart data={data} layout="vertical" margin={{ top: 4, right: 16, left: 8, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" horizontal={false} />
          <XAxis type="number" tickFormatter={(value) => `${Math.round(value / 1000)}k`} stroke={MUTED} fontSize={12} />
          <YAxis type="category" dataKey="name" width={72} stroke={MUTED} fontSize={12} />
          <Tooltip content={moneyTooltip} />
          <Bar dataKey="revenue" fill={PRIMARY} radius={[0, 4, 4, 0]} isAnimationActive={false} name="Revenus" />
        </BarChart>
      </ResponsiveContainer>
    </ChartFrame>
  );
}

export function SalesByDayChart({ data }) {
  if (!data.length) {
    return <p className="text-ink-muted">Aucune vente sur cette période.</p>;
  }
  return (
    <ChartFrame
      title="Ventes par jour"
      table={{
        headers: ["Jour", "Revenus", "Commandes"],
        rows: data.map((row) => [row.day, formatFcfa(row.revenue), String(row.orders)]),
      }}
    >
      <ResponsiveContainer width="100%" height={CHART_HEIGHT}>
        <LineChart data={data} margin={{ top: 8, right: 12, left: 0, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="day" stroke={MUTED} fontSize={12} />
          <YAxis tickFormatter={(value) => `${Math.round(value / 1000)}k`} stroke={MUTED} fontSize={12} width={40} />
          <Tooltip content={moneyTooltip} />
          <Line type="monotone" dataKey="revenue" stroke={PRIMARY} strokeWidth={2} dot={{ r: 3 }} isAnimationActive={false} name="Revenus" />
        </LineChart>
      </ResponsiveContainer>
    </ChartFrame>
  );
}

export function StockLevelChart({ data }) {
  return (
    <ChartFrame
      title="Niveau de stock"
      table={{
        headers: ["Produit", "Quantité", "Unité", "Alerte"],
        rows: data.map((row) => [
          row.name,
          String(row.quantity_available),
          unitLabel(row.unit),
          row.quantity_available <= LOW_STOCK_THRESHOLD ? "Stock bas" : "OK",
        ]),
      }}
    >
      <ResponsiveContainer width="100%" height={CHART_HEIGHT}>
        <BarChart data={data} layout="vertical" margin={{ top: 4, right: 16, left: 8, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" horizontal={false} />
          <XAxis type="number" stroke={MUTED} fontSize={12} allowDecimals={false} />
          <YAxis type="category" dataKey="name" width={88} stroke={MUTED} fontSize={12} />
          <Tooltip
            formatter={(value, _name, item) => [
              `${value} ${unitLabel(item.payload.unit)}`,
              item.payload.quantity_available <= LOW_STOCK_THRESHOLD ? "Stock bas" : "Stock",
            ]}
          />
          <Bar dataKey="quantity_available" radius={[0, 4, 4, 0]} isAnimationActive={false} name="Stock">
            {data.map((row) => (
              <Cell key={row.product_id} fill={row.quantity_available <= LOW_STOCK_THRESHOLD ? DANGER : PRIMARY} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </ChartFrame>
  );
}
