import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { tokenStore } from "../api/tokenStore";
import { AuthProvider, useAuth } from "../features/auth/AuthContext";
import LoginPage from "../features/auth/LoginPage";
import {
  clearDemoSellerProfile,
  DEMO_REFRESH_TOKEN,
  DEMO_SELLER_PROFILE,
  DEMO_SELLER_USER,
  readDemoSellerProfile,
  writeDemoSellerProfile,
} from "../features/auth/demoSeller";
import { profileApi } from "../features/auth/profileApi";
import { getMockDashboard } from "../features/seller/dashboard/mockDashboardData";

function AuthProbe() {
  const { user } = useAuth();
  return <p>{user ? `${user.first_name} ${user.role}` : "anonyme"}</p>;
}

beforeEach(() => {
  tokenStore.clear();
  clearDemoSellerProfile();
});

describe("demo seller registry", () => {
  it("registers Pascal Ondoua / Ferme Ondoua as the owner of the simulated data", () => {
    expect(DEMO_SELLER_USER.first_name).toBe("Pascal");
    expect(DEMO_SELLER_USER.last_name).toBe("Ondoua");
    expect(DEMO_SELLER_USER.role).toBe("seller");
    expect(DEMO_SELLER_PROFILE.farm_name).toBe("Ferme Ondoua");
    expect(DEMO_SELLER_PROFILE.status).toBe("approved");
    expect(DEMO_SELLER_PROFILE.location).toBe("Ambam");
  });

  it("attaches that seller to every mock dashboard period", () => {
    for (const period of ["7d", "30d", "90d"]) {
      const data = getMockDashboard(period);
      expect(data.seller.farm_name).toBe("Ferme Ondoua");
      expect(data.seller.first_name).toBe("Pascal");
      expect(data.seller.id).toBe(DEMO_SELLER_USER.id);
    }
  });

  it("persists demo seller profile edits in the session", () => {
    const updated = writeDemoSellerProfile({ farm_name: "Ferme Ondoua Plus", description: "Mise à jour" });
    expect(updated.farm_name).toBe("Ferme Ondoua Plus");
    expect(readDemoSellerProfile().description).toBe("Mise à jour");
    expect(readDemoSellerProfile().status).toBe("approved");
  });
});

describe("demo seller session", () => {
  it("logs in from the login page and lands on the dashboard route", async () => {
    render(
      <AuthProvider>
        <MemoryRouter initialEntries={["/connexion"]}>
          <Routes>
            <Route path="/connexion" element={<LoginPage />} />
            <Route path="/vendeur/tableau-de-bord" element={<p>Tableau ouvert</p>} />
          </Routes>
        </MemoryRouter>
      </AuthProvider>,
    );
    fireEvent.click(screen.getByRole("button", { name: "Entrer comme vendeur démo" }));
    expect(await screen.findByText("Tableau ouvert")).toBeTruthy();
    expect(tokenStore.getRefresh()).toBe(DEMO_REFRESH_TOKEN);
  });

  it("restores the demo seller after a reload", async () => {
    tokenStore.set("demo-seller-access", DEMO_REFRESH_TOKEN);
    render(
      <AuthProvider>
        <AuthProbe />
      </AuthProvider>,
    );
    expect(await screen.findByText("Pascal seller")).toBeTruthy();
  });

  it("serves and updates the seller profile without calling the API", async () => {
    tokenStore.set("demo-seller-access", DEMO_REFRESH_TOKEN);
    const profile = await profileApi.sellerMe();
    expect(profile.farm_name).toBe("Ferme Ondoua");
    const updated = await profileApi.updateSellerMe({ farm_name: "GIC Ondoua", seller_type: "gic", location: "Ambam", description: "" });
    expect(updated.farm_name).toBe("GIC Ondoua");
    expect(updated.seller_type).toBe("gic");
    expect(await profileApi.sellerMe()).toMatchObject({ farm_name: "GIC Ondoua" });
  });
});
