import { lazy, Suspense } from "react";
import { createBrowserRouter } from "react-router-dom";
import { Layout } from "../components/layout/Layout";
import { Loading } from "../components/ui/States";
import HomePage from "../pages/HomePage";
import NotFoundPage from "../pages/NotFoundPage";

// Lazy-loaded pages keep the first download small (slow connections).
const CatalogPage = lazy(() => import("../features/catalog/CatalogPage"));
const ProductDetailPage = lazy(() => import("../features/catalog/ProductDetailPage"));
const LoginPage = lazy(() => import("../features/auth/LoginPage"));
const RegisterPage = lazy(() => import("../features/auth/RegisterPage"));

const lazyPage = (Page) => (
  <Suspense fallback={<Loading />}>
    <Page />
  </Suspense>
);

// Role-protected routes (RequireRole) are added with the cart, seller and admin tasks.
export const router = createBrowserRouter([
  {
    element: <Layout />,
    children: [
      { path: "/", element: <HomePage /> },
      { path: "/catalogue", element: lazyPage(CatalogPage) },
      { path: "/produits/:id", element: lazyPage(ProductDetailPage) },
      { path: "/connexion", element: lazyPage(LoginPage) },
      { path: "/inscription", element: lazyPage(RegisterPage) },
      { path: "*", element: <NotFoundPage /> },
    ],
  },
]);
