import { Button } from "./Button";

export function Loading({ label = "Chargement…" }) {
  return (
    <p role="status" className="p-6 text-center text-ink-muted">
      {label}
    </p>
  );
}

export function ErrorState({ message, onRetry }) {
  return (
    <div role="alert" className="m-4 rounded-card border border-danger bg-danger-50 p-4 text-danger">
      <p>{message || "Une erreur est survenue."}</p>
      {onRetry && (
        <Button variant="secondary" className="mt-3" onClick={onRetry}>
          Réessayer
        </Button>
      )}
    </div>
  );
}

export function EmptyState({ message }) {
  return <p className="p-6 text-center text-ink-muted">{message}</p>;
}
