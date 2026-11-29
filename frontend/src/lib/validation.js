import { z } from "zod";

// Cameroon mobile number: 9 digits starting with 6, optional +237 prefix.
const PHONE_REGEX = /^(\+?237)?6\d{8}$/;

export const phoneSchema = z
  .string()
  .trim()
  .min(1, "Le numéro de téléphone est obligatoire.")
  .transform((value) => value.replace(/[\s.-]/g, ""))
  .pipe(z.string().regex(PHONE_REGEX, "Entrez un numéro valide, par exemple 6 70 00 00 00."));

export const passwordSchema = z
  .string()
  .min(8, "Le mot de passe doit contenir au moins 8 caractères.");

export const loginSchema = z.object({
  phone: phoneSchema,
  password: z.string().min(1, "Le mot de passe est obligatoire."),
});

export const registerSchema = z
  .object({
    first_name: z.string().trim().min(1, "Le prénom est obligatoire."),
    last_name: z.string().trim().min(1, "Le nom est obligatoire."),
    phone: phoneSchema,
    email: z
      .string()
      .trim()
      .refine((v) => v === "" || z.email().safeParse(v).success, "Adresse e-mail invalide."),
    role: z.enum(["buyer", "seller"], { error: "Choisissez un type de compte." }),
    password: passwordSchema,
    password_confirm: z.string().min(1, "Confirmez le mot de passe."),
  })
  .refine((data) => data.password === data.password_confirm, {
    path: ["password_confirm"],
    message: "Les deux mots de passe ne sont pas identiques.",
  });

export const MAX_IMAGE_SIZE = 2 * 1024 * 1024; // 2 MB: light for slow connections
export const IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"];

// Returns a French error message, or "" when the file is acceptable.
export function validateImageFile(file) {
  if (!IMAGE_TYPES.includes(file.type)) return "Format non accepté. Utilisez JPG, PNG ou WebP.";
  if (file.size > MAX_IMAGE_SIZE) return "La photo est trop lourde (2 Mo maximum).";
  return "";
}

const positiveInt = (label) =>
  z
    .string()
    .trim()
    .min(1, `${label} est obligatoire.`)
    .regex(/^\d+$/, `${label} doit être un nombre entier.`)
    .transform(Number);

export const productSchema = z.object({
  name: z.string().trim().min(2, "Le nom du produit est obligatoire."),
  category: z.string().min(1, "Choisissez une catégorie."),
  description: z.string().trim().max(1000, "La description est trop longue (1000 caractères)."),
  price: positiveInt("Le prix").refine((n) => n > 0, "Le prix doit être supérieur à 0."),
  unit: z.enum(["kg", "piece", "lot"], { error: "Choisissez une unité." }),
  quantity_available: positiveInt("La quantité"),
  location: z.string().trim().min(1, "La localité est obligatoire."),
});
