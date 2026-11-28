import { Link } from "react-router-dom";

export default function NotFoundPage() {
  return (
    <section className="p-6 text-center">
      <h1 className="mb-2 text-2xl font-bold">Page introuvable</h1>
      <Link to="/" className="font-semibold text-primary underline">
        Retour à l'accueil
      </Link>
    </section>
  );
}
