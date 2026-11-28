import { Link, NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../../features/auth/AuthContext";

const linkClass = "inline-flex min-h-11 items-center px-3 font-medium";

export function Layout() {
  const { user, logout } = useAuth();
  return (
    <div className="flex min-h-screen flex-col">
      <header className="bg-primary text-white">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-1 px-2">
          <Link to="/" className={`${linkClass} text-lg font-bold`}>
            AgriElevage Ambam
          </Link>
          <nav aria-label="Navigation principale" className="flex flex-wrap items-center">
            <NavLink to="/catalogue" className={linkClass}>
              Catalogue
            </NavLink>
            {user ? (
              <button type="button" onClick={logout} className={linkClass}>
                Déconnexion
              </button>
            ) : (
              <>
                <NavLink to="/connexion" className={linkClass}>
                  Connexion
                </NavLink>
                <NavLink to="/inscription" className={linkClass}>
                  Inscription
                </NavLink>
              </>
            )}
          </nav>
        </div>
      </header>
      <main className="mx-auto w-full max-w-5xl flex-1 p-4">
        <Outlet />
      </main>
    </div>
  );
}
