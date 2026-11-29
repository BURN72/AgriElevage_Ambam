import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { BottomNav } from "../components/layout/BottomNav";
import { Layout } from "../components/layout/Layout";
import { getNavItems } from "../components/layout/navItems";
import HomePage from "../pages/HomePage";

let currentUser = null;
const logout = vi.fn();
vi.mock("../features/auth/AuthContext", () => ({ useAuth: () => ({ user: currentUser, logout }) }));

const catalog = {
  categories: { data: [{ id: 1, name: "Cultures", parent: null }, { id: 2, name: "Manioc", parent: 1 }] },
  products: { isPending: false, isError: false, isSuccess: true, data: { results: [] } },
};
vi.mock("../features/catalog/useCatalog", () => ({
  useCategories: () => catalog.categories,
  useProducts: () => catalog.products,
}));

const labels = (user) => getNavItems(user).map((item) => item.label);

beforeEach(() => {
  currentUser = null;
  logout.mockClear();
  catalog.products = { isPending: false, isError: false, isSuccess: true, data: { results: [] } };
});

describe("getNavItems", () => {
  it("gives visitors a way to log in", () => {
    expect(labels(null)).toEqual(["Accueil", "Produits", "Connexion"]);
  });

  it("gives buyers the catalogue and profile", () => {
    expect(labels({ role: "buyer" })).toEqual(["Accueil", "Produits", "Profil"]);
  });

  it("gives sellers their products and profile", () => {
    expect(labels({ role: "seller" })).toEqual(["Accueil", "Tableau", "Produits", "Profil"]);
  });

  it("gives admins moderation pages and profile", () => {
    expect(labels({ role: "admin" })).toEqual(["Vendeurs", "Signalements", "Journal", "Profil"]);
  });

  it("never exceeds four entries (wireframes)", () => {
    ["buyer", "seller", "admin"].forEach((role) => expect(getNavItems({ role }).length).toBeLessThanOrEqual(4));
  });
});

describe("BottomNav", () => {
  it("renders one link per item and marks the current page", () => {
    render(
      <MemoryRouter initialEntries={["/catalogue"]}>
        <BottomNav items={getNavItems({ role: "buyer" })} />
      </MemoryRouter>,
    );
    expect(screen.getAllByRole("link")).toHaveLength(3);
    expect(screen.getByRole("link", { name: "Produits" }).getAttribute("aria-current")).toBe("page");
    expect(screen.getByRole("link", { name: "Accueil" }).getAttribute("aria-current")).toBeNull();
  });
});

describe("Layout", () => {
  function renderLayout() {
    return render(
      <MemoryRouter>
        <Routes>
          <Route element={<Layout />}>
            <Route path="/" element={<p>Contenu</p>} />
          </Route>
        </Routes>
      </MemoryRouter>,
    );
  }

  it("shows the page content and both navigations", () => {
    renderLayout();
    expect(screen.getByText("Contenu")).toBeTruthy();
    expect(screen.getByRole("navigation", { name: "Navigation mobile" })).toBeTruthy();
    expect(screen.getByRole("navigation", { name: "Navigation principale" })).toBeTruthy();
  });

  it("lets a logged-in user log out from the wide-screen menu", () => {
    currentUser = { role: "buyer" };
    renderLayout();
    fireEvent.click(screen.getByRole("button", { name: "Déconnexion" }));
    expect(logout).toHaveBeenCalledTimes(1);
  });
});

describe("HomePage", () => {
  function renderHome() {
    return render(
      <MemoryRouter>
        <HomePage />
      </MemoryRouter>,
    );
  }

  it("shows top-level categories only", () => {
    renderHome();
    expect(screen.getByRole("link", { name: "Cultures" }).getAttribute("href")).toBe("/catalogue?category=1");
    expect(screen.queryByRole("link", { name: "Manioc" })).toBeNull();
  });

  it("shows an empty message when there are no products", () => {
    renderHome();
    expect(screen.getByText("Aucun produit pour le moment.")).toBeTruthy();
  });

  it("shows the loading and error states", () => {
    catalog.products = { isPending: true, isError: false, isSuccess: false, data: undefined };
    const { unmount } = renderHome();
    expect(screen.getByRole("status")).toBeTruthy();
    unmount();

    const refetch = vi.fn();
    catalog.products = { isPending: false, isError: true, isSuccess: false, error: {}, refetch };
    renderHome();
    fireEvent.click(screen.getByRole("button", { name: "Réessayer" }));
    expect(refetch).toHaveBeenCalled();
  });

  it("limits recent products to four", () => {
    const results = Array.from({ length: 6 }, (_, i) => ({ id: i + 1, name: `Produit ${i + 1}`, price: 1000, unit: "kg", quantity_available: 5 }));
    catalog.products = { isPending: false, isError: false, isSuccess: true, data: { results } };
    renderHome();
    expect(screen.getAllByRole("heading", { level: 2 }).filter((h) => h.textContent.startsWith("Produit "))).toHaveLength(4);
  });

  it("offers visitors to become sellers, but not logged-in users", () => {
    const { unmount } = renderHome();
    expect(screen.getByRole("link", { name: "Devenir vendeur" }).getAttribute("href")).toBe("/inscription");
    unmount();

    currentUser = { role: "buyer" };
    renderHome();
    expect(screen.queryByRole("link", { name: "Devenir vendeur" })).toBeNull();
  });
});
