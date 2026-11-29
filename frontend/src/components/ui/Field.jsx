import { forwardRef, useId } from "react";

export const Field = forwardRef(function Field({ label, error, hint, as = "input", children, ...props }, ref) {
  const id = useId();
  const Control = as;
  return (
    <div className="flex flex-col gap-1">
      <label htmlFor={id} className="font-medium">
        {label}
      </label>
      <Control
        id={id}
        ref={ref}
        aria-invalid={error ? "true" : undefined}
        aria-describedby={error ? `${id}-error` : undefined}
        className="min-h-11 rounded-control border border-line-strong bg-surface px-3"
        {...props}
      >
        {children}
      </Control>
      {hint && !error && <p className="text-sm text-ink-muted">{hint}</p>}
      {error && (
        <p id={`${id}-error`} role="alert" className="text-sm text-danger">
          {error}
        </p>
      )}
    </div>
  );
});
