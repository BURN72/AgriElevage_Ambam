import { Navigate, Outlet, useLocation } from "react-router-dom";
import { Loading } from "../../components/ui/States";
import { useAuth } from "./AuthContext";

// Route guard: `roles` empty = any logged-in user.
export function RequireRole({ roles = [] }) {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) return <Loading />;
  if (!user) return <Navigate to="/connexion" replace state={{ from: location.pathname }} />;
  if (roles.length > 0 && !roles.includes(user.role)) {
    return <p role="alert" className="p-6 text-center text-danger">Vous n'avez pas accès à cette page.</p>;
  }
  return <Outlet />;
}
