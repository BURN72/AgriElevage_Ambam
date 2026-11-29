import { z } from "zod";
import { phoneSchema } from "../../lib/validation";

export const profileSchema = z.object({
  first_name: z.string().trim().min(1, "Le prénom est obligatoire."),
  last_name: z.string().trim().min(1, "Le nom est obligatoire."),
  phone: phoneSchema,
  email: z
    .string()
    .trim()
    .refine((v) => v === "" || z.email().safeParse(v).success, "Adresse e-mail invalide."),
});

export const SELLER_TYPES = [
  { value: "individual", label: "Individuel" },
  { value: "gic", label: "GIC" },
  { value: "cooperative", label: "Coopérative" },
];

export const sellerProfileSchema = z.object({
  farm_name: z.string().trim().min(2, "Le nom d'exploitation est obligatoire."),
  seller_type: z.enum(["individual", "gic", "cooperative"], { error: "Choisissez un type." }),
  location: z.string().trim().min(1, "La localité est obligatoire."),
  description: z.string().trim().max(1000, "La description est trop longue (1000 caractères)."),
});
