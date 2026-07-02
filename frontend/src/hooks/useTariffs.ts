import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { axiosInstance } from "@/lib/axios";
import { Tariff, PaginatedEnvelope } from "@/types";
import { toast } from "sonner";

interface ListTariffsParams {
  page?: number;
  page_size?: number;
  status?: string;
  contract_id?: string;
  move_type?: string;
  currency?: string;
  container_size?: string;
  sort_by?: string;
  sort_order?: "asc" | "desc";
}

export function useTariffs(params: ListTariffsParams = {}) {
  const queryClient = useQueryClient();

  const queryKey = ["tariffs", params];

  const tariffsQuery = useQuery({
    queryKey,
    queryFn: async () => {
      const { data } = await axiosInstance.get<PaginatedEnvelope<Tariff>>("/tariffs", {
        params: {
          page: params.page ?? 1,
          page_size: params.page_size ?? 20,
          status: params.status || undefined,
          contract_id: params.contract_id || undefined,
          move_type: params.move_type || undefined,
          currency: params.currency || undefined,
          container_size: params.container_size || undefined,
          sort_by: params.sort_by || "created_at",
          sort_order: params.sort_order || "desc",
        },
      });
      return data;
    },
  });

  const createTariffMutation = useMutation({
    mutationFn: async (payload: {
      contract_id: string;
      container_size: string;
      move_type: string;
      currency: string;
      price: string;
      valid_from: string;
      valid_until: string;
    }) => {
      const { data } = await axiosInstance.post<Tariff>("/tariffs", payload);
      return data;
    },
    onSuccess: () => {
      toast.success("Draft tariff created successfully.");
      queryClient.invalidateQueries({ queryKey: ["tariffs"] });
    },
    onError: (err: any) => {
      const detail = err.response?.data?.detail || "Failed to create tariff.";
      toast.error(detail);
    },
  });

  const updateTariffMutation = useMutation({
    mutationFn: async ({
      id,
      payload,
    }: {
      id: string;
      payload: {
        container_size?: string;
        move_type?: string;
        currency?: string;
        price?: string;
        valid_from?: string;
        valid_until?: string;
      };
    }) => {
      const { data } = await axiosInstance.put<Tariff>(`/tariffs/${id}`, payload);
      return data;
    },
    onSuccess: () => {
      toast.success("Tariff updated successfully.");
      queryClient.invalidateQueries({ queryKey: ["tariffs"] });
    },
    onError: (err: any) => {
      const detail = err.response?.data?.detail || "Failed to update tariff.";
      toast.error(detail);
    },
  });

  const deleteTariffMutation = useMutation({
    mutationFn: async (id: string) => {
      await axiosInstance.delete(`/tariffs/${id}`);
    },
    onSuccess: () => {
      toast.success("Tariff deleted successfully.");
      queryClient.invalidateQueries({ queryKey: ["tariffs"] });
    },
    onError: (err: any) => {
      const detail = err.response?.data?.detail || "Failed to delete tariff.";
      toast.error(detail);
    },
  });

  const submitTariffMutation = useMutation({
    mutationFn: async (id: string) => {
      const { data } = await axiosInstance.post<Tariff>(`/tariffs/${id}/submit`);
      return data;
    },
    onSuccess: () => {
      toast.success("Tariff submitted for approval.");
      queryClient.invalidateQueries({ queryKey: ["tariffs"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
    onError: (err: any) => {
      const detail = err.response?.data?.detail || "Failed to submit tariff.";
      toast.error(detail);
    },
  });

  const approveTariffMutation = useMutation({
    mutationFn: async (id: string) => {
      const { data } = await axiosInstance.post<Tariff>(`/tariffs/${id}/approve`);
      return data;
    },
    onSuccess: () => {
      toast.success("Tariff approved successfully.");
      queryClient.invalidateQueries({ queryKey: ["tariffs"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
    onError: (err: any) => {
      const detail = err.response?.data?.detail || "Failed to approve tariff.";
      toast.error(detail);
    },
  });

  const rejectTariffMutation = useMutation({
    mutationFn: async ({ id, rejected_reason }: { id: string; rejected_reason: string }) => {
      const { data } = await axiosInstance.post<Tariff>(`/tariffs/${id}/reject`, {
        rejected_reason,
      });
      return data;
    },
    onSuccess: () => {
      toast.success("Tariff rejected.");
      queryClient.invalidateQueries({ queryKey: ["tariffs"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
    onError: (err: any) => {
      const detail = err.response?.data?.detail || "Failed to reject tariff.";
      toast.error(detail);
    },
  });

  const resubmitTariffMutation = useMutation({
    mutationFn: async (id: string) => {
      const { data } = await axiosInstance.post<Tariff>(`/tariffs/${id}/resubmit`);
      return data;
    },
    onSuccess: () => {
      toast.success("Tariff resubmitted for approval.");
      queryClient.invalidateQueries({ queryKey: ["tariffs"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
    onError: (err: any) => {
      const detail = err.response?.data?.detail || "Failed to resubmit tariff.";
      toast.error(detail);
    },
  });

  return {
    tariffsQuery,
    createTariff: createTariffMutation.mutateAsync,
    isCreating: createTariffMutation.isPending,
    updateTariff: updateTariffMutation.mutateAsync,
    isUpdating: updateTariffMutation.isPending,
    deleteTariff: deleteTariffMutation.mutateAsync,
    isDeleting: deleteTariffMutation.isPending,
    submitTariff: submitTariffMutation.mutateAsync,
    isSubmitting: submitTariffMutation.isPending,
    approveTariff: approveTariffMutation.mutateAsync,
    isApproving: approveTariffMutation.isPending,
    rejectTariff: rejectTariffMutation.mutateAsync,
    isRejecting: rejectTariffMutation.isPending,
    resubmitTariff: resubmitTariffMutation.mutateAsync,
    isResubmitting: resubmitTariffMutation.isPending,
  };
}
