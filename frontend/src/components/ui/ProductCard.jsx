import { Link } from "react-router-dom";
import { formatFcfa, unitLabel } from "../../lib/format";
import { Badge } from "./Badge";

// Product card used in the catalogue, on the home page and on seller profiles.
// Renders a <li>: use it inside a <ul>.
export function ProductCard({ product }) {
  const image = product.images?.[0]?.image;
  const soldOut = product.quantity_available === 0;
  return (
    <li className="overflow-hidden rounded-card bg-surface shadow-card">
      <Link to={`/produits/${product.id}`} className="block">
        {image ? (
          <img src={image} alt={product.name} loading="lazy" className="aspect-[4/3] w-full object-cover" />
        ) : (
          <div className="flex aspect-[4/3] items-center justify-center bg-primary-50 text-ink-muted">Pas de photo</div>
        )}
        <div className="flex flex-col gap-1 p-3">
          <h2 className="font-semibold">{product.name}</h2>
          <p className="font-bold text-primary">
            {formatFcfa(product.price)} / {unitLabel(product.unit)}
          </p>
          {product.location && <p className="text-sm text-ink-muted">{product.location}</p>}
          {product.seller?.farm_name && <p className="text-sm text-ink-muted">{product.seller.farm_name}</p>}
          {soldOut && (
            <span>
              <Badge tone="danger">Épuisé</Badge>
            </span>
          )}
        </div>
      </Link>
    </li>
  );
}
