import { useQueryClient } from "@tanstack/react-query";
import { useNavigate, useParams } from "react-router-dom";
import { ErrorState, Loading } from "../../../components/ui/States";
import { getErrorMessage } from "../../../lib/errors";
import { useProduct } from "../../catalog/useCatalog";
import { ProductForm } from "./ProductForm";
import { sellerProductsApi } from "./sellerProductsApi";

export default function EditProductPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { data: product, isPending, isError, error, refetch } = useProduct(id);

  if (isPending) return <Loading />;
  if (isError) return <ErrorState message={getErrorMessage(error)} onRetry={() => refetch()} />;

  async function onSubmit(values, files) {
    await sellerProductsApi.update(id, values);
    for (const file of files) await sellerProductsApi.uploadImage(id, file);
    await queryClient.invalidateQueries({ queryKey: ["seller-products"] });
    await queryClient.invalidateQueries({ queryKey: ["product", id] });
    navigate("/vendeur/produits", { replace: true });
  }

  return (
    <section className="mx-auto max-w-lg">
      <h1 className="mb-4 text-2xl font-bold">Modifier le produit</h1>
      <ProductForm product={product} onSubmit={onSubmit} submitLabel="Enregistrer" />
    </section>
  );
}
