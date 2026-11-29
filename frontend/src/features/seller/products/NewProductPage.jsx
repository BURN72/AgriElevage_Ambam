import { useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { sellerProductsApi } from "./sellerProductsApi";
import { ProductForm } from "./ProductForm";

export default function NewProductPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  async function onSubmit(values, files) {
    const product = await sellerProductsApi.create(values);
    for (const file of files) await sellerProductsApi.uploadImage(product.id, file);
    await queryClient.invalidateQueries({ queryKey: ["seller-products"] });
    navigate("/vendeur/produits", { replace: true });
  }

  return (
    <section className="mx-auto max-w-lg">
      <h1 className="mb-4 text-2xl font-bold">Publier un produit</h1>
      <ProductForm onSubmit={onSubmit} submitLabel="Publier" />
    </section>
  );
}
