import { describe, expect, it } from "vitest";
import { FARM_TYPES, REPORT_REASONS, SELLER_STATUS, asList } from "../features/admin/sellerLabels";
import { getNavItems } from "../components/layout/navItems";

describe("admin labels", () => {
  it("exposes French seller statuses and farm types", () => {
    expect(SELLER_STATUS.pending.label).toBe("En attente de validation");
    expect(FARM_TYPES.gic).toBe("GIC");
  });

  it("lists report reasons from the wireframes", () => {
    expect(REPORT_REASONS.map((r) => r.label)).toEqual([
      "Prix trompeur",
      "Produit interdit",
      "Photo inappropriée",
      "Autre",
    ]);
  });

  it("normalizes paginated API lists", () => {
    expect(asList([{ id: 1 }])).toHaveLength(1);
    expect(asList({ results: [{ id: 2 }, { id: 3 }] })).toHaveLength(2);
  });
});

describe("admin navigation", () => {
  it("shows moderation links for administrators", () => {
    const items = getNavItems({ role: "admin" });
    expect(items.map((i) => i.to)).toEqual([
      "/admin/vendeurs",
      "/admin/signalements",
      "/admin/journal",
      "/profil",
    ]);
  });
});
