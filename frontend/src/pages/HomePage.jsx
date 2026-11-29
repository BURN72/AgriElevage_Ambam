import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Button, buttonClasses } from "../components/ui/Button";
import { Field } from "../components/ui/Field";
import { ProductCard } from "../components/ui/ProductCard";
import { EmptyState, ErrorState, Loading } from "../components/ui/States";
import { useAuth } from "../features/auth/AuthContext";
import { useCategories, useProducts } from "../features/catalog/useCatalog";
import { getErrorMessage } from "../lib/errors";

const RECENT_COUNT = 4;

export default function HomePage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [query, setQuery] = useState("");
  const categories = useCategories();
  const recent = useProducts({ ordering: "-created_at" });

  const topCategories = (categories.data ?? []).filter((category) => !category.parent);
  const recentProducts = (recent.data?.results ?? []).slice(0, RECENT_COUNT);

  function onSearch(event) {
    event.preventDefault();
    const search = query.trim();
    navigate(search ? `/catalogue?search=${encodeURIComponent(search)}` : "/catalogue");
  }

  return (
    <div className="flex flex-col gap-8">
      <section className="flex flex-col items-start gap-3 rounded-card bg-primary-50 p-4">
        <h1 className="text-2xl font-bold text-primary-dark md:text-3xl">
          Achetez directement aux producteurs d'Ambam
        </h1>
        <p className="text-ink-muted">Produits agricoles et d'élevage frais, près de chez vous.</p>
        <Link to="/catalogue" className={buttonClasses("primary")}>
          Voir les produits
        </Link>
      </section>

      <form role="search" onSubmit={onSearch} className="flex flex-col gap-3 sm:flex-row sm:items-end">
        <div className="flex-1">
          <Field label="Que cherchez-vous ?" type="search" value={query} onChange={(e) => setQuery(e.target.value)} />
        </div>
        <Button type="submit">Rechercher</Button>
      </form>

      {topCategories.length > 0 && (
        <section aria-labelledby="home-categories">
          <h2 id="home-categories" className="mb-3 text-xl font-bold">
            Catégories
          </h2>
          <ul className="grid grid-cols-2 gap-3 md:grid-cols-4">
            {topCategories.map((category) => (
              <li key={category.id}>
                <Link
                  to={`/catalogue?category=${category.id}`}
                  className="flex min-h-14 items-center justify-center rounded-card bg-surface p-3 text-center font-semibold shadow-card"
                >
                  {category.name}
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section aria-labelledby="home-recent">
        <h2 id="home-recent" className="mb-3 text-xl font-bold">
          Produits récents
        </h2>
        {recent.isPending && <Loading label="Chargement des produits…" />}
        {recent.isError && <ErrorState message={getErrorMessage(recent.error)} onRetry={() => recent.refetch()} />}
        {recent.isSuccess && recentProducts.length === 0 && <EmptyState message="Aucun produit pour le moment." />}
        {recentProducts.length > 0 && (
          <>
            <ul className="grid grid-cols-2 gap-3 md:grid-cols-4">
              {recentProducts.map((product) => (
                <ProductCard key={product.id} product={product} />
              ))}
            </ul>
            <div className="mt-4 text-center">
              <Link to="/catalogue" className={buttonClasses("secondary")}>
                Voir tout
              </Link>
            </div>
          </>
        )}
      </section>

      {!user && (
        <section className="flex flex-col items-start gap-3 rounded-card bg-accent-50 p-4">
          <h2 className="text-xl font-bold text-accent-dark">Vous produisez ?</h2>
          <p>Vendez vos produits directement aux acheteurs d'Ambam.</p>
          <Link to="/inscription" className={buttonClasses("secondary")}>
            Devenir vendeur
          </Link>
        </section>
      )}
    </div>
  );
}
