import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { Button } from "../../components/ui/Button";
import { Field } from "../../components/ui/Field";
import { getErrorMessage } from "../../lib/errors";
import { loginSchema } from "../../lib/validation";
import { useAuth } from "./AuthContext";

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [serverError, setServerError] = useState("");
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm({ resolver: zodResolver(loginSchema) });

  async function onSubmit(values) {
    setServerError("");
    try {
      await login(values);
      navigate(location.state?.from ?? "/", { replace: true });
    } catch (error) {
      setServerError(getErrorMessage(error));
    }
  }

  return (
    <section className="mx-auto max-w-md">
      <h1 className="mb-4 text-2xl font-bold">Connexion</h1>
      <form onSubmit={handleSubmit(onSubmit)} noValidate className="flex flex-col gap-4">
        <Field label="Téléphone" type="tel" inputMode="tel" autoComplete="tel" error={errors.phone?.message} {...register("phone")} />
        <Field label="Mot de passe" type="password" autoComplete="current-password" error={errors.password?.message} {...register("password")} />
        {serverError && (
          <p role="alert" className="rounded-control bg-danger-50 p-3 text-danger">
            {serverError}
          </p>
        )}
        <Button type="submit" loading={isSubmitting}>
          Se connecter
        </Button>
      </form>
      <p className="mt-4">
        Pas encore de compte ?{" "}
        <Link to="/inscription" className="font-semibold text-primary underline">
          Créer un compte
        </Link>
      </p>
    </section>
  );
}
