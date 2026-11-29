// Logo files live in frontend/public/ (sources: docs/assets/logo/).
// - horizontal: symbol + name, for light backgrounds (cream background built in)
// - horizontal-dark: same on dark green, for dark backgrounds
// - symbol: app icon only
// The name is part of the image, so the alt text carries it for screen readers.
const VARIANTS = {
  horizontal: { src: "/logo-horizontal.svg", width: 152, height: 40 },
  "horizontal-dark": { src: "/logo-horizontal-sombre.svg", width: 152, height: 40 },
  symbol: { src: "/logo-symbole.svg", width: 40, height: 40 },
};

export function Logo({ variant = "horizontal", className = "" }) {
  const { src, width, height } = VARIANTS[variant] ?? VARIANTS.horizontal;
  return <img src={src} alt="AgriElevage Ambam" width={width} height={height} className={className} />;
}
