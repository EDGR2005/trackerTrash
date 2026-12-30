import { createBrowserRouter, Link } from "react-router-dom";
import { RequireRole, RequireSession } from "@/features/auth/components/guards";
import { ChangePasswordView } from "@/features/auth/views/ChangePasswordView";
import { LoginView } from "@/features/auth/views/LoginView";
import { DropOffPointsView } from "@/features/eco-guide/views/DropOffPointsView";
import { SeparationGuideView } from "@/features/eco-guide/views/SeparationGuideView";
import { TipsView } from "@/features/eco-guide/views/TipsView";
import { MapView } from "@/features/public-map/views/MapView";
import { AdminLayout, OperatorLayout } from "./layouts/StaffLayout";
import { PublicLayout } from "./layouts/PublicLayout";

function NotFound() {
  return (
    <main className="auth-page">
      <div className="card auth-card">
        <h1>Página no encontrada</h1>
        <Link to="/">← Volver al mapa del camión</Link>
      </div>
    </main>
  );
}

// El operador y el tablero se cargan solo cuando hacen falta: la ciudadanía no los descarga.
export const router = createBrowserRouter([
  {
    element: <PublicLayout />,
    children: [
      { index: true, element: <MapView /> },
      { path: "separar", element: <SeparationGuideView /> },
      { path: "tips", element: <TipsView /> },
      { path: "acopio", element: <DropOffPointsView /> },
    ],
  },
  { path: "entrar", element: <LoginView /> },
  { path: "contrasena", element: <RequireSession><ChangePasswordView /></RequireSession> },
  {
    path: "operador",
    element: <RequireRole role="operator"><OperatorLayout /></RequireRole>,
    children: [
      {
        index: true,
        lazy: async () => ({ Component: (await import("@/features/operator/views/TripControlView")).TripControlView }),
      },
    ],
  },
  {
    path: "tablero",
    element: <RequireRole role="admin"><AdminLayout /></RequireRole>,
    children: [
      {
        index: true,
        lazy: async () => ({ Component: (await import("@/features/admin/views/ActiveTripsView")).ActiveTripsView }),
      },
      {
        path: "rutas",
        lazy: async () => ({ Component: (await import("@/features/admin/views/RoutesView")).RoutesView }),
      },
      {
        path: "rutas/:routeId",
        lazy: async () => ({ Component: (await import("@/features/admin/views/RouteEditorView")).RouteEditorView }),
      },
    ],
  },
  { path: "*", element: <NotFound /> },
]);
