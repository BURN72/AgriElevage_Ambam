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
