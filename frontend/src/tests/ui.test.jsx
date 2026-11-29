import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Logo } from "../components/ui/Logo";
import { PageHeader } from "../components/ui/PageHeader";
import { ProductCard } from "../components/ui/ProductCard";

const product = {
  id: 7,
  name: "Plantain",
  price: 2500,
  unit: "piece",
  location: "Ambam",
  quantity_available: 12,
  seller: { id: 3, farm_name: "Ferme Ondoua" },
  images: [],
};

function renderCard(overrides = {}) {
  return render(
    <MemoryRouter>
      <ul>
        <ProductCard product={{ ...product, ...overrides }} />
      </ul>
    </MemoryRouter>,
  );
}

describe("Button", () => {
  it("is disabled and busy while loading", () => {
    render(<Button loading>Envoyer</Button>);
    const button = screen.getByRole("button");
    expect(button.disabled).toBe(true);
    expect(button.getAttribute("aria-busy")).toBe("true");
    expect(button.textContent).toBe("Veuillez patienter…");
  });

  it("supports the ghost variant and keeps a 44 px touch target", () => {
    render(<Button variant="ghost">Annuler</Button>);
    const button = screen.getByRole("button", { name: "Annuler" });
    expect(button.className).toContain("min-h-11");
    expect(button.className).toContain("bg-transparent");
  });
});

describe("Badge", () => {
  it("shows its text label", () => {
    render(<Badge tone="danger">Épuisé</Badge>);
    expect(screen.getByText("Épuisé")).toBeTruthy();
  });
});

describe("PageHeader", () => {
  it("renders the title as a level 1 heading with an optional action", () => {
    render(<PageHeader title="Mon profil" action={<button type="button">Action</button>} />);
    expect(screen.getByRole("heading", { level: 1, name: "Mon profil" })).toBeTruthy();
    expect(screen.getByRole("button", { name: "Action" })).toBeTruthy();
  });
});

describe("ProductCard", () => {
  it("shows name, price in FCFA, location and seller, and links to the product", () => {
    renderCard();
    expect(screen.getByText("Plantain")).toBeTruthy();
    expect(screen.getByText(/2\s?500\s?FCFA \/ pièce/)).toBeTruthy();
    expect(screen.getByText("Ferme Ondoua")).toBeTruthy();
    expect(screen.getByRole("link").getAttribute("href")).toBe("/produits/7");
    expect(screen.queryByText("Épuisé")).toBeNull();
  });

  it("shows a placeholder when there is no photo", () => {
    renderCard();
    expect(screen.getByText("Pas de photo")).toBeTruthy();
  });

  it("shows the sold-out badge when stock is zero", () => {
    renderCard({ quantity_available: 0 });
    expect(screen.getByText("Épuisé")).toBeTruthy();
  });
});

describe("Logo", () => {
  it("uses the horizontal logo by default, with the site name as alt text", () => {
    render(<Logo />);
    const image = screen.getByRole("img", { name: "AgriElevage Ambam" });
    expect(image.getAttribute("src")).toBe("/logo-horizontal.svg");
    expect(image.getAttribute("width")).toBe("152");
    expect(image.getAttribute("height")).toBe("40");
  });

  it.each([
    ["horizontal-dark", "/logo-horizontal-sombre.svg"],
    ["symbol", "/logo-symbole.svg"],
  ])("supports the %s variant", (variant, src) => {
    render(<Logo variant={variant} />);
    expect(screen.getByRole("img", { name: "AgriElevage Ambam" }).getAttribute("src")).toBe(src);
  });
});
