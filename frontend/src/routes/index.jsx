import { lazy, Suspense } from "react";
import { createBrowserRouter } from "react-router-dom";
import { Layout } from "../components/layout/Layout";
import { Loading } from "../components/ui/States";
import { RequireRole } from "../features/auth/RequireRole";
import HomePage from "../pages/HomePage";
import NotFoundPage from "../pages/NotFoundPage";

// Lazy-loaded pages keep the first download small (slow connections).
const CatalogPage = lazy(() => import("../features/catalog/CatalogPage"));
const ProductDetailPage = lazy(() => import("../features/catalog/ProductDetailPage"));
const LoginPage = lazy(() => import("../features/auth/LoginPage"));
const RegisterPage = lazy(() => import("../features/auth/RegisterPage"));
const ProfilePage = lazy(() => import("../features/auth/ProfilePage"));
const SellerPublicPage = lazy(() => import("../pages/SellerPublicPage"));

const MyProductsPage = lazy(() => import("../features/seller/products/MyProductsPage"));
const NewProductPage = lazy(() => import("../features/seller/products/NewProductPage"));
const EditProductPage = lazy(() => import("../features/seller/products/EditProductPage"));
const DashboardPage = lazy(() => import("../features/seller/dashboard/DashboardPage"));

const SellersAdminPage = lazy(() => import("../features/admin/SellersAdminPage"));
const ReportsAdminPage = lazy(() => import("../features/admin/ReportsAdminPage"));
const AuditLogPage = lazy(() => import("../features/admin/AuditLogPage"));

const lazyPage = (Page) => (
  <Suspense fallback={<Loading />}>
    <Page />
  </Suspense>
);

export const router = createBrowserRouter([
  {
    element: <Layout />,
    children: [
      { path: "/", element: <HomePage /> },
      { path: "/catalogue", element: lazyPage(CatalogPage) },
      { path: "/produits/:id", element: lazyPage(ProductDetailPage) },
      { path: "/connexion", element: lazyPage(LoginPage) },
      { path: "/inscription", element: lazyPage(RegisterPage) },
      { path: "/vendeurs/:id", element: lazyPage(SellerPublicPage) },
      {
        element: <RequireRole />,
        children: [{ path: "/profil", element: lazyPage(ProfilePage) }],
      },
      {
        element: <RequireRole roles={["seller"]} />,
        children: [
          { path: "/vendeur/tableau-de-bord", element: lazyPage(DashboardPage) },
          { path: "/vendeur/produits", element: lazyPage(MyProductsPage) },
          { path: "/vendeur/produits/nouveau", element: lazyPage(NewProductPage) },
          { path: "/vendeur/produits/:id/modifier", element: lazyPage(EditProductPage) },
        ],
      },
      {
        element: <RequireRole roles={["admin"]} />,
        children: [
          { path: "/admin/vendeurs", element: lazyPage(SellersAdminPage) },
          { path: "/admin/signalements", element: lazyPage(ReportsAdminPage) },
          { path: "/admin/journal", element: lazyPage(AuditLogPage) },
        ],
      },
      { path: "*", element: <NotFoundPage /> },
    ],
  },
]);
