import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Button } from "../../components/ui/Button";
import { Field } from "../../components/ui/Field";
import { ProductCard } from "../../components/ui/ProductCard";
import { EmptyState, ErrorState, Loading } from "../../components/ui/States";
import { getErrorMessage } from "../../lib/errors";
import { useCategories, useProducts } from "./useCatalog";

const SORTS = [
  { value: "-created_at", label: "Plus récents" },
  { value: "price", label: "Prix croissant" },
  { value: "-price", label: "Prix décroissant" },
];

export default function CatalogPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const search = searchParams.get("search") ?? "";
  const category = searchParams.get("category") ?? "";
  const ordering = searchParams.get("ordering") ?? "-created_at";
  const page = Number(searchParams.get("page") ?? 1);
  const [draft, setDraft] = useState(search);

  const categories = useCategories();
  const products = useProducts({ search: search || undefined, category: category || undefined, ordering, page });

  function update(changes) {
    const next = new URLSearchParams(searchParams);
    Object.entries({ page: 1, ...changes }).forEach(([key, value]) => {
      if (value === "" || value === undefined || (key === "page" && value === 1)) next.delete(key);
      else next.set(key, String(value));
    });
    setSearchParams(next);
  }

  const list = products.data?.results ?? [];

  return (
    <section>
      <h1 className="mb-4 text-2xl font-bold">Catalogue</h1>
      <form
        role="search"
        className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-end"
        onSubmit={(event) => {
          event.preventDefault();
          update({ search: draft.trim() });
        }}
      >
        <div className="flex-1">
          <Field label="Rechercher un produit" type="search" value={draft} onChange={(e) => setDraft(e.target.value)} />
        </div>
        <Button type="submit">Rechercher</Button>
      </form>
      <div className="mb-4 grid gap-3 sm:grid-cols-2">
        <Field label="Catégorie" as="select" value={category} onChange={(e) => update({ category: e.target.value })}>
          <option value="">Toutes les catégories</option>
          {categories.data?.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </Field>
        <Field label="Trier par" as="select" value={ordering} onChange={(e) => update({ ordering: e.target.value })}>
          {SORTS.map((s) => (
            <option key={s.value} value={s.value}>
              {s.label}
            </option>
          ))}
        </Field>
      </div>

      {products.isPending && <Loading label="Chargement des produits…" />}
      {products.isError && <ErrorState message={getErrorMessage(products.error)} onRetry={() => products.refetch()} />}
      {products.isSuccess && list.length === 0 && <EmptyState message="Aucun produit ne correspond à votre recherche." />}
      {list.length > 0 && (
        <ul className="grid grid-cols-2 gap-3 md:grid-cols-3">
          {list.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </ul>
      )}

      {(products.data?.previous || products.data?.next) && (
        <nav aria-label="Pagination" className="mt-6 flex items-center justify-between">
          <Button variant="secondary" disabled={!products.data.previous} onClick={() => update({ page: page - 1 })}>
            Précédent
          </Button>
          <span>Page {page}</span>
          <Button variant="secondary" disabled={!products.data.next} onClick={() => update({ page: page + 1 })}>
            Suivant
          </Button>
        </nav>
      )}
    </section>
  );
}
