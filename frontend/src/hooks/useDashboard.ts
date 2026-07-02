import { useQuery } from "@tanstack/react-query";
import { axiosInstance } from "@/lib/axios";
import { useAuth } from "@/store/authStore";

export interface DashboardData {
  total_contracts: number;
  total_tariffs: number;
  status_breakdown: {
    DRAFT: number;
    PENDING: number;
    APPROVED: number;
    REJECTED: number;
  };
  move_type_breakdown: {
    IMPORT: number;
    EXPORT: number;
    TRANSSHIPMENT: number;
  };
  currency_breakdown: {
    USD: number;
    EUR: number;
  };
  average_price: string | null;
  pending_approvals: Array<{
    id: string;
    contract_id: string;
    contract_name: string;
    container_size: string;
    move_type: string;
    currency: string;
    price: string;
    creator_email: string;
    created_at: string;
  }>;
  recent_activity: Array<{
    id: string;
    contract_name: string;
    container_size: string;
    move_type: string;
    status: string;
    price: string;
    currency: string;
    updated_at: string;
  }>;
}

export function useDashboard() {
  const { user } = useAuth();
  const isApprover = user?.role === "APPROVER";

  const dashboardQuery = useQuery({
    queryKey: ["dashboard"],
    queryFn: async () => {
      const { data } = await axiosInstance.get<DashboardData>("/dashboard");
      return data;
    },
    enabled: isApprover, // Enable query execution only for the Approver role
  });

  return {
    dashboardQuery,
  };
}
