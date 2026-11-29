import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Button } from "../../../components/ui/Button";
import { Field } from "../../../components/ui/Field";
import { getErrorMessage, getFieldErrors } from "../../../lib/errors";
import { productSchema, validateImageFile } from "../../../lib/validation";
import { useCategories } from "../../catalog/useCatalog";

function toDefaults(product) {
  if (!product) return { unit: "kg", category: "" };
  return {
    name: product.name,
    category: String(product.category?.id ?? product.category ?? ""),
    description: product.description ?? "",
    price: String(product.price),
    unit: product.unit,
    quantity_available: String(product.quantity_available),
    location: product.location ?? "",
  };
}

// onSubmit(values, files) must return a promise; errors are shown in the form.
export function ProductForm({ product, onSubmit, submitLabel }) {
  const categories = useCategories();
  const [files, setFiles] = useState([]);
  const [fileError, setFileError] = useState("");
  const [serverError, setServerError] = useState("");
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm({ resolver: zodResolver(productSchema), defaultValues: toDefaults(product) });

  function onFilesChange(event) {
    const selected = Array.from(event.target.files ?? []);
    const problem = selected.map(validateImageFile).find(Boolean) ?? "";
    setFileError(problem);
    setFiles(problem ? [] : selected);
  }

  async function submit(values) {
    setServerError("");
    try {
      await onSubmit(values, files);
    } catch (error) {
      const fieldErrors = getFieldErrors(error);
      Object.entries(fieldErrors).forEach(([field, message]) => setError(field, { message }));
      setServerError(Object.keys(fieldErrors).length ? "" : getErrorMessage(error));
    }
  }

  return (
    <form onSubmit={handleSubmit(submit)} noValidate className="flex flex-col gap-4">
      <Field label="Nom du produit" error={errors.name?.message} {...register("name")} />
      <Field label="Catégorie" as="select" error={errors.category?.message} {...register("category")}>
        <option value="">Choisir…</option>
        {categories.data?.map((c) => (
          <option key={c.id} value={c.id}>
            {c.name}
          </option>
        ))}
      </Field>
      <Field label="Description" as="textarea" rows={4} error={errors.description?.message} {...register("description")} />
      <Field label="Prix (FCFA)" inputMode="numeric" error={errors.price?.message} {...register("price")} />
      <Field label="Unité de vente" as="select" error={errors.unit?.message} {...register("unit")}>
        <option value="kg">Au kilo</option>
        <option value="piece">À la pièce</option>
        <option value="lot">Au lot</option>
      </Field>
      <Field label="Quantité disponible" inputMode="numeric" error={errors.quantity_available?.message} {...register("quantity_available")} />
      <Field label="Localité" error={errors.location?.message} {...register("location")} />
      <Field
        label="Photos (JPG, PNG ou WebP, 2 Mo maximum chacune)"
        type="file"
        accept="image/jpeg,image/png,image/webp"
        multiple
        error={fileError}
        onChange={onFilesChange}
      />
      {files.length > 0 && <p className="text-sm text-ink-muted">{files.length} photo(s) sélectionnée(s).</p>}
      {serverError && (
        <p role="alert" className="rounded-control bg-danger-50 p-3 text-danger">
          {serverError}
        </p>
      )}
      <Button type="submit" loading={isSubmitting}>
        {submitLabel}
      </Button>
    </form>
  );
}
