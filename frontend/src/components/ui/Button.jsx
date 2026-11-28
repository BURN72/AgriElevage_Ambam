const VARIANTS = {
  primary: "bg-primary text-white hover:bg-primary-dark",
  secondary: "bg-surface text-primary border border-primary hover:bg-primary-50",
  danger: "bg-danger text-white hover:opacity-90",
};

export function Button({ variant = "primary", loading = false, className = "", children, disabled, ...props }) {
  return (
    <button
      type="button"
      disabled={disabled || loading}
      className={`inline-flex min-h-11 items-center justify-center rounded-control px-4 font-semibold disabled:opacity-60 ${VARIANTS[variant]} ${className}`}
      {...props}
    >
      {loading ? "Veuillez patienter…" : children}
    </button>
  );
}
