import { NavLink } from "react-router-dom";

// Fixed bar at the bottom of the screen on mobile (hidden from 768 px).
export function BottomNav({ items }) {
  return (
    <nav aria-label="Navigation mobile" className="fixed inset-x-0 bottom-0 z-10 border-t border-line bg-surface md:hidden">
      <ul className="grid" style={{ gridTemplateColumns: `repeat(${items.length}, minmax(0, 1fr))` }}>
        {items.map((item) => (
          <li key={item.to}>
            <NavLink
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `flex min-h-14 items-center justify-center px-1 text-center text-sm ${
                  isActive ? "bg-primary-50 font-bold text-primary-dark" : "font-medium text-ink-muted"
                }`
              }
            >
              {item.label}
            </NavLink>
          </li>
        ))}
      </ul>
    </nav>
  );
}
