import { Navigate } from "react-router-dom";
import { useAuth } from "@/store/authStore";

interface ProtectedRouteProps {
  children: React.ReactNode;
}

export function ProtectedRoute({ children }: ProtectedRouteProps) {
  const { isAuthenticated, token } = useAuth();

  // If loading states are required, we could check context flags,
  // but since our Context initial state pulls from localStorage synchronously,
  // we can immediately check isAuthenticated.
  if (!isAuthenticated || !token) {
    return <Navigate to="/login" replace />;
  }

  return <>{children}</>;
}
