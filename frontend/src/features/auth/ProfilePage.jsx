import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Link } from "react-router-dom";
import { Button, buttonClasses } from "../../components/ui/Button";
import { Field } from "../../components/ui/Field";
import { PageHeader } from "../../components/ui/PageHeader";
import { getErrorMessage, getFieldErrors } from "../../lib/errors";
import { useAuth } from "./AuthContext";
import { profileApi } from "./profileApi";
import { profileSchema } from "./profileSchemas";
import { SellerProfileForm } from "./SellerProfileForm";

const ROLE_LABELS = { buyer: "Acheteur", seller: "Vendeur", admin: "Administrateur" };

export default function ProfilePage() {
  const { user, updateUser, logout } = useAuth();
  const [serverError, setServerError] = useState("");
  const [saved, setSaved] = useState(false);
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm({
    resolver: zodResolver(profileSchema),
    defaultValues: {
      first_name: user.first_name ?? "",
      last_name: user.last_name ?? "",
      phone: user.phone ?? "",
      email: user.email ?? "",
    },
  });

  async function onSubmit(values) {
    setServerError("");
    setSaved(false);
    try {
      updateUser(await profileApi.updateMe(values));
      setSaved(true);
    } catch (error) {
      const fieldErrors = getFieldErrors(error);
      Object.entries(fieldErrors).forEach(([field, message]) => setError(field, { message }));
      setServerError(Object.keys(fieldErrors).length ? "" : getErrorMessage(error));
    }
  }

  return (
    <div className="mx-auto flex max-w-md flex-col gap-6">
      <PageHeader title="Mon profil" />
      <p>
        Compte : <strong>{ROLE_LABELS[user.role] ?? user.role}</strong>
      </p>

      <form onSubmit={handleSubmit(onSubmit)} noValidate className="flex flex-col gap-4">
        <Field label="Prénom" autoComplete="given-name" error={errors.first_name?.message} {...register("first_name")} />
        <Field label="Nom" autoComplete="family-name" error={errors.last_name?.message} {...register("last_name")} />
        <Field label="Téléphone" type="tel" inputMode="tel" autoComplete="tel" error={errors.phone?.message} {...register("phone")} />
        <Field label="E-mail (facultatif)" type="email" autoComplete="email" error={errors.email?.message} {...register("email")} />
        {serverError && (
          <p role="alert" className="rounded-control bg-danger-50 p-3 text-danger">
            {serverError}
          </p>
        )}
        {saved && (
          <p role="status" className="rounded-control bg-primary-50 p-3 text-primary-dark">
            Profil enregistré.
          </p>
        )}
        <Button type="submit" loading={isSubmitting}>
          Enregistrer
        </Button>
      </form>

      {user.role === "seller" && (
        <>
          <SellerProfileForm />
          <Link to="/vendeur/tableau-de-bord" className={buttonClasses("secondary")}>
            Tableau de bord
          </Link>
          <Link to="/vendeur/produits" className={buttonClasses("ghost")}>
            Mes produits
          </Link>
        </>
      )}

      <Button variant="ghost" onClick={logout}>
        Se déconnecter
      </Button>
    </div>
  );
}
