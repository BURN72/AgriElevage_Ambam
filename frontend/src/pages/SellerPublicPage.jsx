import { useQuery } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import { ProductCard } from "../components/ui/ProductCard";
import { EmptyState, ErrorState, Loading } from "../components/ui/States";
import { SellerStatusBadge } from "../features/auth/SellerStatusBadge";
import { SELLER_TYPES } from "../features/auth/profileSchemas";
import { profileApi } from "../features/auth/profileApi";
import { useProducts } from "../features/catalog/useCatalog";
import { getErrorMessage } from "../lib/errors";

// Public seller profile: /vendeurs/:id
export default function SellerPublicPage() {
  const { id } = useParams();
  const seller = useQuery({ queryKey: ["seller", id], queryFn: () => profileApi.publicSeller(id) });
  const products = useProducts({ seller: id });

  if (seller.isPending) return <Loading />;
  if (seller.isError) return <ErrorState message={getErrorMessage(seller.error)} onRetry={() => seller.refetch()} />;

  const profile = seller.data;
  const typeLabel = SELLER_TYPES.find((t) => t.value === profile.seller_type)?.label;
  const list = products.data?.results ?? [];

  return (
    <article className="flex flex-col gap-6">
      <Link to="/catalogue" className="inline-flex min-h-11 items-center font-medium text-primary underline">
        ← Retour au catalogue
      </Link>
      <header className="flex flex-col gap-2">
        <h1 className="text-2xl font-bold">{profile.farm_name}</h1>
        {profile.status === "approved" && <SellerStatusBadge status="approved" />}
        <p className="text-ink-muted">{[typeLabel, profile.location].filter(Boolean).join(" · ")}</p>
      </header>
      {profile.description && (
        <section aria-labelledby="seller-about">
          <h2 id="seller-about" className="mb-2 text-xl font-bold">
            À propos
          </h2>
          <p className="whitespace-pre-line">{profile.description}</p>
        </section>
      )}
      <section aria-labelledby="seller-products">
        <h2 id="seller-products" className="mb-3 text-xl font-bold">
          Ses produits
        </h2>
        {products.isPending && <Loading label="Chargement des produits…" />}
        {products.isError && <ErrorState message={getErrorMessage(products.error)} onRetry={() => products.refetch()} />}
        {products.isSuccess && list.length === 0 && <EmptyState message="Ce vendeur n'a pas encore de produit." />}
        {list.length > 0 && (
          <ul className="grid grid-cols-2 gap-3 md:grid-cols-3">
            {list.map((product) => (
              <ProductCard key={product.id} product={product} />
            ))}
          </ul>
        )}
      </section>
    </article>
  );
}
