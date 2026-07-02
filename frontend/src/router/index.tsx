import { createBrowserRouter, RouterProvider, Navigate } from "react-router-dom";
import { AppLayout } from "@/components/layout/AppLayout";
import { LoginPage } from "@/pages/LoginPage";
import { ContractsPage } from "@/pages/ContractsPage";
import { TariffsPage } from "@/pages/TariffsPage";
import { DashboardPage } from "@/pages/DashboardPage";
import { NotFoundPage } from "@/pages/NotFoundPage";
import { ProtectedRoute } from "@/components/auth/ProtectedRoute";
import { RoleGuard } from "@/components/auth/RoleGuard";

const router = createBrowserRouter([
  {
    path: "/login",
    element: <LoginPage />,
  },
  {
    path: "/",
    element: (
      <ProtectedRoute>
        <AppLayout />
      </ProtectedRoute>
    ),
    children: [
      {
        path: "",
        element: <Navigate to="/contracts" replace />,
      },
      {
        path: "dashboard",
        element: (
          <RoleGuard allowedRoles={["APPROVER"]} fallback={<Navigate to="/contracts" replace />}>
            <DashboardPage />
          </RoleGuard>
        ),
      },
      {
        path: "contracts",
        element: <ContractsPage />,
      },
      {
        path: "tariffs",
        element: <TariffsPage />,
      },
    ],
  },
  {
    path: "*",
    element: <NotFoundPage />,
  },
]);

export function AppRouter() {
  return <RouterProvider router={router} />;
}
