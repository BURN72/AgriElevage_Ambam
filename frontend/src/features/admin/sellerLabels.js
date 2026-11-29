export const SELLER_STATUS = {
  pending: { label: "En attente de validation", tone: "warning" },
  approved: { label: "Validé", tone: "success" },
  rejected: { label: "Rejeté", tone: "danger" },
  suspended: { label: "Suspendu", tone: "danger" },
};

export const FARM_TYPES = {
  individual: "Individuel",
  gic: "GIC",
  cooperative: "Coopérative",
};

export const REPORT_REASONS = [
  { value: "misleading_price", label: "Prix trompeur" },
  { value: "forbidden_product", label: "Produit interdit" },
  { value: "inappropriate_photo", label: "Photo inappropriée" },
  { value: "other", label: "Autre" },
];

export const REPORT_STATUS = {
  open: { label: "Ouvert", tone: "warning" },
  resolved: { label: "Clos", tone: "success" },
};

export function asList(data) {
  return Array.isArray(data) ? data : (data?.results ?? []);
}

export function formatDate(value) {
  if (!value) return "";
  return new Intl.DateTimeFormat("fr-FR", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "Africa/Douala",
  }).format(new Date(value));
}
