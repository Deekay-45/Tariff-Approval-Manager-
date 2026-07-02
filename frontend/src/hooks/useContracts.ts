import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { axiosInstance } from "@/lib/axios";
import { Contract, PaginatedEnvelope } from "@/types";
import { toast } from "sonner";

interface ListContractsParams {
  page?: number;
  page_size?: number;
  search?: string;
}

export function useContracts(params: ListContractsParams = {}) {
  const queryClient = useQueryClient();

  const queryKey = ["contracts", params];

  const contractsQuery = useQuery({
    queryKey,
    queryFn: async () => {
      const { data } = await axiosInstance.get<PaginatedEnvelope<Contract>>("/contracts", {
        params: {
          page: params.page ?? 1,
          page_size: params.page_size ?? 20,
          search: params.search || undefined,
        },
      });
      return data;
    },
  });

  const createContractMutation = useMutation({
    mutationFn: async (payload: { name: string; valid_from: string; valid_until: string }) => {
      const { data } = await axiosInstance.post<Contract>("/contracts", payload);
      return data;
    },
    onSuccess: () => {
      toast.success("Contract created successfully.");
      queryClient.invalidateQueries({ queryKey: ["contracts"] });
    },
    onError: (err: any) => {
      const detail = err.response?.data?.detail || "Failed to create contract.";
      toast.error(detail);
    },
  });

  const updateContractMutation = useMutation({
    mutationFn: async ({
      id,
      payload,
    }: {
      id: string;
      payload: { name?: string; valid_from?: string; valid_until?: string };
    }) => {
      const { data } = await axiosInstance.put<Contract>(`/contracts/${id}`, payload);
      return data;
    },
    onSuccess: () => {
      toast.success("Contract updated successfully.");
      queryClient.invalidateQueries({ queryKey: ["contracts"] });
    },
    onError: (err: any) => {
      const detail = err.response?.data?.detail || "Failed to update contract.";
      toast.error(detail);
    },
  });

  const deleteContractMutation = useMutation({
    mutationFn: async (id: string) => {
      await axiosInstance.delete(`/contracts/${id}`);
    },
    onSuccess: () => {
      toast.success("Contract deleted successfully.");
      queryClient.invalidateQueries({ queryKey: ["contracts"] });
    },
    onError: (err: any) => {
      const detail = err.response?.data?.detail || "Failed to delete contract.";
      toast.error(detail);
    },
  });

  return {
    contractsQuery,
    createContract: createContractMutation.mutateAsync,
    isCreating: createContractMutation.isPending,
    updateContract: updateContractMutation.mutateAsync,
    isUpdating: updateContractMutation.isPending,
    deleteContract: deleteContractMutation.mutateAsync,
    isDeleting: deleteContractMutation.isPending,
  };
}
