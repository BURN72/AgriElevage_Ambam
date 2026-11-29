import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Link, useNavigate } from "react-router-dom";
import { Button } from "../../components/ui/Button";
import { Field } from "../../components/ui/Field";
import { getErrorMessage, getFieldErrors } from "../../lib/errors";
import { registerSchema } from "../../lib/validation";
import { authApi } from "./authApi";
import { useAuth } from "./AuthContext";

export default function RegisterPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [serverError, setServerError] = useState("");
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm({ resolver: zodResolver(registerSchema), defaultValues: { role: "buyer" } });

  async function onSubmit(values) {
    setServerError("");
    try {
      await authApi.register(values);
      await login({ phone: values.phone, password: values.password });
      navigate("/", { replace: true });
    } catch (error) {
      const fieldErrors = getFieldErrors(error);
      Object.entries(fieldErrors).forEach(([field, message]) => setError(field, { message }));
      setServerError(Object.keys(fieldErrors).length ? "" : getErrorMessage(error));
    }
  }

  return (
    <section className="mx-auto max-w-md">
      <h1 className="mb-4 text-2xl font-bold">Créer un compte</h1>
      <form onSubmit={handleSubmit(onSubmit)} noValidate className="flex flex-col gap-4">
        <Field label="Prénom" autoComplete="given-name" error={errors.first_name?.message} {...register("first_name")} />
        <Field label="Nom" autoComplete="family-name" error={errors.last_name?.message} {...register("last_name")} />
        <Field label="Téléphone" type="tel" inputMode="tel" autoComplete="tel" error={errors.phone?.message} {...register("phone")} />
        <Field label="E-mail (facultatif)" type="email" autoComplete="email" error={errors.email?.message} {...register("email")} />
        <Field label="Type de compte" as="select" error={errors.role?.message} {...register("role")}>
          <option value="buyer">Acheteur</option>
          <option value="seller">Vendeur</option>
        </Field>
        <Field label="Mot de passe" type="password" autoComplete="new-password" hint="Au moins 8 caractères." error={errors.password?.message} {...register("password")} />
        <Field label="Confirmer le mot de passe" type="password" autoComplete="new-password" error={errors.password_confirm?.message} {...register("password_confirm")} />
        {serverError && (
          <p role="alert" className="rounded-control bg-danger-50 p-3 text-danger">
            {serverError}
          </p>
        )}
        <Button type="submit" loading={isSubmitting}>
          Créer mon compte
        </Button>
      </form>
      <p className="mt-4">
        Déjà inscrit ?{" "}
        <Link to="/connexion" className="font-semibold text-primary underline">
          Se connecter
        </Link>
      </p>
    </section>
  );
}
