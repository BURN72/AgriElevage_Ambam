import { Link } from "react-router-dom";

export default function HomePage() {
  return (
    <section className="flex flex-col items-start gap-4">
      <h1 className="text-3xl font-bold">Produits frais d'Ambam, directement des producteurs</h1>
      <p className="text-ink-muted">Achetez des produits agricoles et d'élevage près de chez vous.</p>
      <Link to="/catalogue" className="inline-flex min-h-11 items-center rounded-control bg-primary px-4 font-semibold text-white">
        Voir le catalogue
      </Link>
    </section>
  );
}
