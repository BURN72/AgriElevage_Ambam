import { describe, expect, it } from "vitest";
import { loginSchema, registerSchema } from "../lib/validation";
import { formatFcfa } from "../lib/format";

const validRegister = {
  first_name: "Awa",
  last_name: "Mbala",
  phone: "6 70 00 00 00",
  email: "",
  role: "buyer",
  password: "motdepasse1",
  password_confirm: "motdepasse1",
};

describe("validation", () => {
  it("normalizes a valid phone number", () => {
    expect(loginSchema.parse({ phone: "6 70 00 00 00", password: "x" }).phone).toBe("670000000");
  });

  it("rejects an invalid phone number with a French message", () => {
    const result = loginSchema.safeParse({ phone: "123", password: "x" });
    expect(result.success).toBe(false);
    expect(result.error.issues[0].message).toMatch(/numéro valide/);
  });

  it("accepts a valid registration", () => {
    expect(registerSchema.safeParse(validRegister).success).toBe(true);
  });

  it("rejects mismatching passwords", () => {
    const result = registerSchema.safeParse({ ...validRegister, password_confirm: "autre" });
    expect(result.error.issues[0].path).toEqual(["password_confirm"]);
  });

  it("formats FCFA amounts", () => {
    expect(formatFcfa(1500)).toMatch(/^1\s?500 FCFA$/);
  });
});
