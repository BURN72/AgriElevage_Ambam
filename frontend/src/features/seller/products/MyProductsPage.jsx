import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { EmptyState, ErrorState, Loading } from "../../../components/ui/States";
import { getErrorMessage } from "../../../lib/errors";
import { formatFcfa, unitLabel } from "../../../lib/format";
import { sellerProductsApi } from "./sellerProductsApi";

export default function MyProductsPage() {
  const { data, isPending, isError, error, refetch } = useQuery({
    queryKey: ["seller-products"],
    queryFn: () => sellerProductsApi.mine(),
  });
  const products = data?.results ?? [];

  return (
    <section>
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <h1 className="text-2xl font-bold">Mes produits</h1>
        <Link to="/vendeur/produits/nouveau" className="inline-flex min-h-11 items-center rounded-control bg-primary px-4 font-semibold text-white">
          Publier un produit
        </Link>
      </div>
      {isPending && <Loading />}
      {isError && <ErrorState message={getErrorMessage(error)} onRetry={() => refetch()} />}
      {data && products.length === 0 && <EmptyState message="Vous n'avez pas encore publié de produit." />}
      {products.length > 0 && (
        <ul className="flex flex-col gap-3">
          {products.map((p) => (
            <li key={p.id} className="flex items-center justify-between gap-2 rounded-card bg-surface p-3 shadow-card">
              <div>
                <p className="font-semibold">{p.name}</p>
                <p className="text-sm text-ink-muted">
                  {formatFcfa(p.price)} / {unitLabel(p.unit)} · Stock : {p.quantity_available}
                </p>
              </div>
              <Link to={`/vendeur/produits/${p.id}/modifier`} className="inline-flex min-h-11 items-center font-semibold text-primary underline">
                Modifier
              </Link>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
