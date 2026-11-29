const TONES = {
  neutral: "bg-primary-50 text-primary-dark",
  success: "bg-primary-100 text-primary-dark",
  warning: "bg-warning-50 text-warning border border-warning",
  danger: "bg-danger-50 text-danger border border-danger",
  info: "bg-info-50 text-info border border-info",
};

// Always shows a text label: the meaning never relies on color alone.
export function Badge({ tone = "neutral", className = "", children }) {
  return (
    <span className={`inline-flex items-center rounded-control px-2 py-0.5 text-sm font-semibold ${TONES[tone]} ${className}`}>
      {children}
    </span>
  );
}
