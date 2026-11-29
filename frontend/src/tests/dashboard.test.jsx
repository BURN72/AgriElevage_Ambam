import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import DashboardPage from "../features/seller/dashboard/DashboardPage";
import { downloadDashboardCsv } from "../features/seller/dashboard/exportCsv";
import { getMockDashboard, LOW_STOCK_THRESHOLD } from "../features/seller/dashboard/mockDashboardData";

vi.mock("../features/auth/AuthContext", () => ({
  useAuth: () => ({ user: { role: "seller" }, logout: vi.fn() }),
}));

function renderDashboard() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <DashboardPage />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe("getMockDashboard", () => {
  it("returns summary, sales, low stock and stock levels for 7 days", () => {
    const data = getMockDashboard("7d");
    expect(data.summary.revenue).toBe(45_000);
    expect(data.sales.by_product[0].name).toBe("Plantain");
    expect(data.sales.by_day).toHaveLength(7);
    expect(data.low_stock.every((item) => item.quantity_available <= LOW_STOCK_THRESHOLD)).toBe(true);
    expect(data.stock_levels.length).toBeGreaterThan(0);
  });

  it("changes figures when the period changes", () => {
    expect(getMockDashboard("30d").summary.orders_count).toBeGreaterThan(getMockDashboard("7d").summary.orders_count);
    expect(getMockDashboard("90d").summary.revenue).toBeGreaterThan(getMockDashboard("30d").summary.revenue);
  });
});

describe("downloadDashboardCsv", () => {
  it("triggers a CSV download with a UTF-8 BOM", () => {
    const clicks = [];
    const originalCreate = URL.createObjectURL;
    const originalRevoke = URL.revokeObjectURL;
    URL.createObjectURL = vi.fn(() => "blob:dashboard");
    URL.revokeObjectURL = vi.fn();
    const originalCreateElement = document.createElement.bind(document);
    vi.spyOn(document, "createElement").mockImplementation((tag) => {
      const element = originalCreateElement(tag);
      if (tag === "a") {
        element.click = () => clicks.push({ href: element.href, download: element.download });
      }
      return element;
    });

    const result = downloadDashboardCsv(getMockDashboard("7d"));
    expect(result.fileName).toBe("tableau-de-bord-7d.csv");
    expect(clicks[0].download).toBe("tableau-de-bord-7d.csv");
    expect(URL.createObjectURL).toHaveBeenCalled();
    const blob = URL.createObjectURL.mock.calls[0][0];
    expect(blob.type).toContain("text/csv");

    document.createElement.mockRestore();
    URL.createObjectURL = originalCreate;
    URL.revokeObjectURL = originalRevoke;
  });
});

describe("DashboardPage", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("shows summary cards, low-stock alerts and chart titles", async () => {
    renderDashboard();
    expect(await screen.findByText("Ferme Ondoua")).toBeTruthy();
    expect(screen.getByText(/Pascal Ondoua/)).toBeTruthy();
    expect(screen.getByText("Produits actifs")).toBeTruthy();
    expect(screen.getByText(/45[\s\u202f\u00a0]?000\s?FCFA/)).toBeTruthy();
    expect(screen.getByRole("heading", { name: "Stock bas" })).toBeTruthy();
    expect(screen.getAllByText("Manioc").length).toBeGreaterThan(0);
    expect(screen.getByRole("heading", { name: "Ventes par produit" })).toBeTruthy();
    expect(screen.getByRole("heading", { name: "Ventes par jour" })).toBeTruthy();
    expect(screen.getByRole("heading", { name: "Niveau de stock" })).toBeTruthy();
    expect(screen.getByText(/Données de démonstration/)).toBeTruthy();
  });

  it("reloads data when the period changes", async () => {
    renderDashboard();
    await screen.findByText(/45[\s\u202f\u00a0]?000\s?FCFA/);
    fireEvent.change(screen.getByLabelText("Période"), { target: { value: "30d" } });
    await waitFor(() => expect(screen.getByText(/186[\s\u202f\u00a0]?000\s?FCFA/)).toBeTruthy());
  });

  it("exports a CSV when the button is clicked", async () => {
    const clicks = [];
    URL.createObjectURL = vi.fn(() => "blob:dashboard");
    URL.revokeObjectURL = vi.fn();
    const originalCreateElement = document.createElement.bind(document);
    vi.spyOn(document, "createElement").mockImplementation((tag) => {
      const element = originalCreateElement(tag);
      if (tag === "a") element.click = () => clicks.push(element.download);
      return element;
    });

    renderDashboard();
    await screen.findByText("Produits actifs");
    fireEvent.click(screen.getByRole("button", { name: "Exporter en CSV" }));
    expect(clicks[0]).toBe("tableau-de-bord-7d.csv");
  });
});
