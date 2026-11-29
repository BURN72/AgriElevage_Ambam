const VARIANTS = {
  primary: "bg-primary text-white hover:bg-primary-dark",
  secondary: "bg-surface text-primary border border-primary hover:bg-primary-50",
  danger: "bg-danger text-white hover:opacity-90",
  ghost: "bg-transparent text-primary hover:bg-primary-50",
};

// Also used to style links that look like buttons (<Link className={buttonClasses("primary")}>).
export function buttonClasses(variant = "primary", className = "") {
  return `inline-flex min-h-11 items-center justify-center rounded-control px-4 font-semibold disabled:opacity-60 ${VARIANTS[variant]} ${className}`;
}

export function Button({ variant = "primary", loading = false, className = "", children, disabled, ...props }) {
  return (
    <button
      type="button"
      disabled={disabled || loading}
      aria-busy={loading || undefined}
      className={buttonClasses(variant, className)}
      {...props}
    >
      {loading ? "Veuillez patienter…" : children}
    </button>
  );
}
