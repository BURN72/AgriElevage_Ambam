import { Link, NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../../features/auth/AuthContext";
import { Logo } from "../ui/Logo";
import { BottomNav } from "./BottomNav";
import { InstallPrompt } from "../pwa/InstallPrompt";
import { OfflineBanner } from "../pwa/OfflineBanner";
import { getNavItems } from "./navItems";

const linkClass = "inline-flex min-h-11 items-center px-3 font-medium";
const navLinkClass = ({ isActive }) => `${linkClass} ${isActive ? "font-bold text-primary underline" : "text-ink"}`;

export function Layout() {
  const { user, logout } = useAuth();
  const items = getNavItems(user);
  return (
    <div className="flex min-h-screen flex-col">
      <OfflineBanner />
      <InstallPrompt />
      <header className="border-b border-line bg-canvas">
        <div className="mx-auto flex max-w-5xl items-center justify-between gap-1 px-2">
          <Link to="/" className="inline-flex min-h-14 items-center px-1" aria-label="AgriElevage Ambam, accueil">
            <Logo />
          </Link>
          {/* Menu for wide screens; phones use the bottom bar. */}
          <nav aria-label="Navigation principale" className="hidden items-center md:flex">
            {items
              .filter((item) => item.to !== "/")
              .map((item) => (
                <NavLink key={item.to} to={item.to} end={item.end} className={navLinkClass}>
                  {item.label}
                </NavLink>
              ))}
            {user ? (
              <button type="button" onClick={logout} className={`${linkClass} text-ink`}>
                Déconnexion
              </button>
            ) : (
              <NavLink to="/inscription" className={navLinkClass}>
                Inscription
              </NavLink>
            )}
          </nav>
        </div>
      </header>
      <main className="mx-auto w-full max-w-5xl flex-1 p-4 pb-20 md:pb-4">
        <Outlet />
      </main>
      <BottomNav items={items} />
    </div>
  );
}
