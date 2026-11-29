import { describe, expect, it } from "vitest";
import { productSchema, validateImageFile } from "../lib/validation";

const valid = { name: "Tomates", category: "1", description: "", price: "500", unit: "kg", quantity_available: "20", location: "Ambam" };

describe("product validation", () => {
  it("accepts a valid product and converts numbers", () => {
    const result = productSchema.parse(valid);
    expect(result.price).toBe(500);
    expect(result.quantity_available).toBe(20);
  });

  it("rejects a zero price and a decimal quantity", () => {
    const zero = productSchema.safeParse({ ...valid, price: "0" });
    expect(zero.error.issues[0].message).toBe("Le prix doit être supérieur à 0.");
    const decimal = productSchema.safeParse({ ...valid, quantity_available: "2,5" });
    expect(decimal.error.issues[0].message).toBe("La quantité doit être un nombre entier.");
  });

  it("rejects bad image type and size", () => {
    expect(validateImageFile({ type: "application/pdf", size: 10 })).toMatch(/Format/);
    expect(validateImageFile({ type: "image/png", size: 3 * 1024 * 1024 })).toMatch(/trop lourde/);
    expect(validateImageFile({ type: "image/png", size: 1000 })).toBe("");
  });
});
