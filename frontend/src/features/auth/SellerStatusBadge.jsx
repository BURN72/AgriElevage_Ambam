import { Badge } from "../../components/ui/Badge";

// Seller statuses from docs/03-architecture.md (SellerStatus).
const STATUSES = {
  pending: { label: "En attente de validation", tone: "warning" },
  approved: { label: "Validé", tone: "success" },
  rejected: { label: "Rejeté", tone: "danger" },
  suspended: { label: "Suspendu", tone: "danger" },
};

export function SellerStatusBadge({ status }) {
  const known = STATUSES[status];
  return <Badge tone={known?.tone ?? "neutral"}>{known?.label ?? "Statut inconnu"}</Badge>;
}
