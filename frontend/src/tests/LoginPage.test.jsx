import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import LoginPage from "../features/auth/LoginPage";

const login = vi.fn();
const loginAsDemoSeller = vi.fn();
vi.mock("../features/auth/AuthContext", () => ({ useAuth: () => ({ login, loginAsDemoSeller }) }));

function renderPage() {
  return render(
    <MemoryRouter>
      <LoginPage />
    </MemoryRouter>,
  );
}

describe("LoginPage", () => {
  it("shows French errors when fields are empty", async () => {
    renderPage();
    fireEvent.click(screen.getByRole("button", { name: "Se connecter" }));
    expect(await screen.findByText("Le numéro de téléphone est obligatoire.")).toBeTruthy();
    expect(login).not.toHaveBeenCalled();
  });

  it("offers the demo seller entry point", () => {
    renderPage();
    fireEvent.click(screen.getByRole("button", { name: "Entrer comme vendeur démo" }));
    expect(loginAsDemoSeller).toHaveBeenCalledTimes(1);
  });

  it("shows the API error message on failure", async () => {
    login.mockRejectedValueOnce({ response: { status: 401, data: { error: { message: "Identifiants incorrects." } } } });
    renderPage();
    fireEvent.change(screen.getByLabelText("Téléphone"), { target: { value: "670000000" } });
    fireEvent.change(screen.getByLabelText("Mot de passe"), { target: { value: "secret" } });
    fireEvent.click(screen.getByRole("button", { name: "Se connecter" }));
    await waitFor(() => expect(screen.getByText("Identifiants incorrects.")).toBeTruthy());
  });
});
