import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import ProfilePage from "../features/auth/ProfilePage";
import { profileApi } from "../features/auth/profileApi";
import { profileSchema, sellerProfileSchema } from "../features/auth/profileSchemas";
import { SellerStatusBadge } from "../features/auth/SellerStatusBadge";
import SellerPublicPage from "../pages/SellerPublicPage";

let currentUser;
const updateUser = vi.fn();
const logout = vi.fn();
vi.mock("../features/auth/AuthContext", () => ({ useAuth: () => ({ user: currentUser, updateUser, logout }) }));
vi.mock("../features/auth/profileApi", () => ({
  profileApi: { updateMe: vi.fn(), sellerMe: vi.fn(), updateSellerMe: vi.fn(), publicSeller: vi.fn() },
}));
const productsState = { isPending: false, isError: false, isSuccess: true, data: { results: [] } };
vi.mock("../features/catalog/useCatalog", () => ({ useProducts: () => productsState }));

const buyer = { id: 1, role: "buyer", first_name: "Chantal", last_name: "Mballa", phone: "670000000", email: "" };

function renderWithProviders(ui, path = "/") {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[path]}>{ui}</MemoryRouter>
    </QueryClientProvider>,
  );
}

beforeEach(() => {
  currentUser = buyer;
  vi.clearAllMocks();
});

describe("profile schemas", () => {
  it("rejects an invalid phone number and e-mail", () => {
    const result = profileSchema.safeParse({ first_name: "A", last_name: "B", phone: "123", email: "x" });
    expect(result.success).toBe(false);
    const messages = result.error.issues.map((i) => i.message);
    expect(messages).toContain("Entrez un numéro valide, par exemple 6 70 00 00 00.");
    expect(messages).toContain("Adresse e-mail invalide.");
  });

  it("accepts an empty e-mail", () => {
    expect(profileSchema.safeParse({ first_name: "A", last_name: "B", phone: "6 70 00 00 00", email: "" }).success).toBe(true);
  });

  it("requires a farm name and a known seller type", () => {
    const result = sellerProfileSchema.safeParse({ farm_name: "", seller_type: "other", location: "", description: "" });
    expect(result.success).toBe(false);
  });
});

describe("SellerStatusBadge", () => {
  it.each([
    ["pending", "En attente de validation"],
    ["approved", "Validé"],
    ["rejected", "Rejeté"],
    ["suspended", "Suspendu"],
  ])("labels %s in French", (status, label) => {
    render(<SellerStatusBadge status={status} />);
    expect(screen.getByText(label)).toBeTruthy();
  });
});

describe("ProfilePage (buyer)", () => {
  it("pre-fills the form and does not show the seller section", () => {
    renderWithProviders(<ProfilePage />);
    expect(screen.getByLabelText("Prénom").value).toBe("Chantal");
    expect(screen.getByLabelText("Téléphone").value).toBe("670000000");
    expect(screen.queryByText("Mon exploitation")).toBeNull();
  });

  it("shows French errors and does not call the API when a field is empty", async () => {
    renderWithProviders(<ProfilePage />);
    fireEvent.change(screen.getByLabelText("Prénom"), { target: { value: "" } });
    fireEvent.click(screen.getByRole("button", { name: "Enregistrer" }));
    expect(await screen.findByText("Le prénom est obligatoire.")).toBeTruthy();
    expect(profileApi.updateMe).not.toHaveBeenCalled();
  });

  it("saves the profile and updates the session user", async () => {
    profileApi.updateMe.mockResolvedValueOnce({ ...buyer, first_name: "Chantale" });
    renderWithProviders(<ProfilePage />);
    fireEvent.change(screen.getByLabelText("Prénom"), { target: { value: "Chantale" } });
    fireEvent.click(screen.getByRole("button", { name: "Enregistrer" }));
    expect(await screen.findByText("Profil enregistré.")).toBeTruthy();
    expect(updateUser).toHaveBeenCalledWith(expect.objectContaining({ first_name: "Chantale" }));
  });

  it("shows API field errors (phone already used)", async () => {
    profileApi.updateMe.mockRejectedValueOnce({
      response: { status: 400, data: { error: { message: "x", details: { phone: ["Ce numéro est déjà utilisé."] } } } },
    });
    renderWithProviders(<ProfilePage />);
    fireEvent.click(screen.getByRole("button", { name: "Enregistrer" }));
    expect(await screen.findByText("Ce numéro est déjà utilisé.")).toBeTruthy();
  });

  it("logs out", () => {
    renderWithProviders(<ProfilePage />);
    fireEvent.click(screen.getByRole("button", { name: "Se déconnecter" }));
    expect(logout).toHaveBeenCalled();
  });
});

describe("ProfilePage (seller)", () => {
  beforeEach(() => {
    currentUser = { ...buyer, role: "seller" };
  });

  it("warns that a pending seller cannot publish yet", async () => {
    profileApi.sellerMe.mockResolvedValueOnce({ farm_name: "Ferme Ondoua", seller_type: "individual", location: "Ambam", description: "", status: "pending" });
    renderWithProviders(<ProfilePage />);
    expect(await screen.findByText("En attente de validation")).toBeTruthy();
    expect(screen.getByText(/doit être validé par un administrateur/)).toBeTruthy();
    expect(screen.getByLabelText("Nom d'exploitation").value).toBe("Ferme Ondoua");
  });

  it("shows the rejection reason", async () => {
    profileApi.sellerMe.mockResolvedValueOnce({ farm_name: "Ferme", seller_type: "gic", location: "Ambam", description: "", status: "rejected", rejection_reason: "Photo illisible" });
    renderWithProviders(<ProfilePage />);
    expect(await screen.findByText("Motif : Photo illisible")).toBeTruthy();
  });

  it("saves the seller profile", async () => {
    profileApi.sellerMe.mockResolvedValueOnce({ farm_name: "Ferme", seller_type: "gic", location: "Ambam", description: "", status: "approved" });
    profileApi.updateSellerMe.mockResolvedValueOnce({ farm_name: "Ferme Neuve", seller_type: "gic", location: "Ambam", description: "", status: "approved" });
    renderWithProviders(<ProfilePage />);
    fireEvent.change(await screen.findByLabelText("Nom d'exploitation"), { target: { value: "Ferme Neuve" } });
    fireEvent.click(screen.getByRole("button", { name: "Enregistrer l'exploitation" }));
    await waitFor(() => expect(screen.getByText("Exploitation enregistrée.")).toBeTruthy());
    expect(profileApi.updateSellerMe).toHaveBeenCalledWith(expect.objectContaining({ farm_name: "Ferme Neuve" }));
  });

  it("shows an error with a retry button when the seller profile fails to load", async () => {
    profileApi.sellerMe.mockRejectedValueOnce({});
    renderWithProviders(<ProfilePage />);
    expect(await screen.findByRole("button", { name: "Réessayer" })).toBeTruthy();
  });
});

describe("SellerPublicPage", () => {
  function renderPublic() {
    return renderWithProviders(
      <Routes>
        <Route path="/vendeurs/:id" element={<SellerPublicPage />} />
      </Routes>,
      "/vendeurs/3",
    );
  }

  it("shows the seller identity and the empty product list", async () => {
    profileApi.publicSeller.mockResolvedValueOnce({ id: 3, farm_name: "Ferme Ondoua", seller_type: "gic", location: "Ambam", description: "Cacao et plantain", status: "approved" });
    renderPublic();
    expect(await screen.findByRole("heading", { level: 1, name: "Ferme Ondoua" })).toBeTruthy();
    expect(screen.getByText("GIC · Ambam")).toBeTruthy();
    expect(screen.getByText("Validé")).toBeTruthy();
    expect(screen.getByText("Cacao et plantain")).toBeTruthy();
    expect(screen.getByText("Ce vendeur n'a pas encore de produit.")).toBeTruthy();
  });

  it("shows an error state when the seller is not found", async () => {
    profileApi.publicSeller.mockRejectedValueOnce({ response: { status: 404, data: {} } });
    renderPublic();
    expect(await screen.findByText("Élément introuvable.")).toBeTruthy();
  });
});
