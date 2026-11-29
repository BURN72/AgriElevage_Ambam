const UNIT_LABELS = { kg: "kg", piece: "pièce", lot: "lot" };

export function formatFcfa(amount) {
  return `${new Intl.NumberFormat("fr-FR").format(Math.round(amount))} FCFA`;
}

export function unitLabel(unit) {
  return UNIT_LABELS[unit] ?? unit;
}
