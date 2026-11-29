import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Button } from "../../components/ui/Button";
import { Field } from "../../components/ui/Field";
import { ErrorState, Loading } from "../../components/ui/States";
import { getErrorMessage, getFieldErrors } from "../../lib/errors";
import { profileApi } from "./profileApi";
import { SELLER_TYPES, sellerProfileSchema } from "./profileSchemas";
import { SellerStatusBadge } from "./SellerStatusBadge";

const STATUS_MESSAGES = {
  pending: "Votre compte doit être validé par un administrateur avant de publier un produit.",
  rejected: "Votre profil a été rejeté. Corrigez vos informations puis contactez l'équipe.",
  suspended: "Votre compte est suspendu. Vous ne pouvez plus publier de produit.",
};

function SellerForm({ profile }) {
  const queryClient = useQueryClient();
  const [serverError, setServerError] = useState("");
  const [saved, setSaved] = useState(false);
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm({
    resolver: zodResolver(sellerProfileSchema),
    defaultValues: {
      farm_name: profile.farm_name ?? "",
      seller_type: profile.seller_type ?? "individual",
      location: profile.location ?? "",
      description: profile.description ?? "",
    },
  });

  async function onSubmit(values) {
    setServerError("");
    setSaved(false);
    try {
      const updated = await profileApi.updateSellerMe(values);
      queryClient.setQueryData(["seller-profile"], updated);
      setSaved(true);
    } catch (error) {
      const fieldErrors = getFieldErrors(error);
      Object.entries(fieldErrors).forEach(([field, message]) => setError(field, { message }));
      setServerError(Object.keys(fieldErrors).length ? "" : getErrorMessage(error));
    }
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} noValidate className="flex flex-col gap-4">
      <Field label="Nom d'exploitation" error={errors.farm_name?.message} {...register("farm_name")} />
      <Field label="Type" as="select" error={errors.seller_type?.message} {...register("seller_type")}>
        {SELLER_TYPES.map((type) => (
          <option key={type.value} value={type.value}>
            {type.label}
          </option>
        ))}
      </Field>
      <Field label="Localité" error={errors.location?.message} {...register("location")} />
      <Field label="Description" as="textarea" rows={4} error={errors.description?.message} {...register("description")} />
      {serverError && (
        <p role="alert" className="rounded-control bg-danger-50 p-3 text-danger">
          {serverError}
        </p>
      )}
      {saved && (
        <p role="status" className="rounded-control bg-primary-50 p-3 text-primary-dark">
          Exploitation enregistrée.
        </p>
      )}
      <Button type="submit" loading={isSubmitting}>
        Enregistrer l'exploitation
      </Button>
    </form>
  );
}

export function SellerProfileForm() {
  const { data, isPending, isError, error, refetch } = useQuery({
    queryKey: ["seller-profile"],
    queryFn: profileApi.sellerMe,
  });

  return (
    <section aria-labelledby="seller-section" className="flex flex-col gap-4 rounded-card bg-surface p-4 shadow-card">
      <h2 id="seller-section" className="text-xl font-bold">
        Mon exploitation
      </h2>
      {isPending && <Loading />}
      {isError && <ErrorState message={getErrorMessage(error)} onRetry={() => refetch()} />}
      {data && (
        <>
          <p className="flex flex-wrap items-center gap-2">
            Statut : <SellerStatusBadge status={data.status} />
          </p>
          {STATUS_MESSAGES[data.status] && (
            <p className="rounded-control bg-warning-50 p-3 text-warning">{STATUS_MESSAGES[data.status]}</p>
          )}
          {data.rejection_reason && <p>Motif : {data.rejection_reason}</p>}
          <SellerForm profile={data} />
        </>
      )}
    </section>
  );
}
