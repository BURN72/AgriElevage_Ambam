import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Button } from "../../components/ui/Button";
import { ErrorState, Loading } from "../../components/ui/States";
import { useAuth } from "../auth/AuthContext";
import { ReportProductModal } from "../admin/ReportProductModal";
import { getErrorMessage } from "../../lib/errors";
import { formatFcfa, unitLabel } from "../../lib/format";
import { useProduct } from "./useCatalog";

export default function ProductDetailPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const [reportOpen, setReportOpen] = useState(false);
  const { data: product, isPending, isError, error, refetch } = useProduct(id);

  if (isPending) return <Loading />;
  if (isError) return <ErrorState message={getErrorMessage(error)} onRetry={() => refetch()} />;

  const available = product.quantity_available > 0;
  return (
    <article className="flex flex-col gap-4">
      <Link to="/catalogue" className="inline-flex min-h-11 items-center font-medium text-primary underline">
        ← Retour au catalogue
      </Link>
      {product.images?.length > 0 ? (
        <div className="flex snap-x gap-2 overflow-x-auto">
          {product.images.map((img, index) => (
            <img
              key={img.id ?? index}
              src={img.image}
              alt={`${product.name}, photo ${index + 1}`}
              className="aspect-[4/3] w-4/5 shrink-0 snap-center rounded-card object-cover md:w-1/2"
            />
          ))}
        </div>
      ) : (
        <div className="flex aspect-[4/3] items-center justify-center rounded-card bg-primary-50 text-ink-muted">Pas de photo</div>
      )}
      <h1 className="text-2xl font-bold">{product.name}</h1>
      <p className="text-xl font-bold text-primary">
        {formatFcfa(product.price)} / {unitLabel(product.unit)}
      </p>
      <p className={available ? "text-success" : "text-danger"}>
        {available ? `En stock : ${product.quantity_available} ${unitLabel(product.unit)}` : "Rupture de stock"}
      </p>
      {product.location && <p>Localité : {product.location}</p>}
      {product.description && <p className="whitespace-pre-line">{product.description}</p>}
      {product.seller?.id && (
        <p>
          Vendeur :{" "}
          <Link to={`/vendeurs/${product.seller.id}`} className="font-semibold text-primary underline">
            {product.seller.farm_name ?? "Voir le profil"}
          </Link>
        </p>
      )}
      {user && (
        <Button variant="secondary" onClick={() => setReportOpen(true)}>
          Signaler ce produit
        </Button>
      )}
      <ReportProductModal open={reportOpen} productId={product.id} onClose={() => setReportOpen(false)} />
    </article>
  );
}
