import { useState } from "react";
import { useTariffs } from "@/hooks/useTariffs";
import { useQuery } from "@tanstack/react-query";
import { axiosInstance } from "@/lib/axios";
import { PageHeader } from "@/components/ui/PageHeader";
import { SkeletonTable } from "@/components/ui/SkeletonTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { formatCurrency, formatDate } from "@/lib/utils";
import {
  Plus,
  ChevronLeft,
  ChevronRight,
  Filter,
  Check,
  X,
  Send,
  Edit2,
  Trash2,
  RefreshCw,
  Eye,
  Info,
} from "lucide-react";
import { useAuth } from "@/store/authStore";
import { RoleGuard } from "@/components/auth/RoleGuard";
import { TariffStatusBadge } from "@/components/tariffs/TariffStatusBadge";
import { Contract, Tariff } from "@/types";

// Dialog Components
import { TariffDialog } from "@/components/tariffs/TariffDialog";
import { TariffWorkflowDialog } from "@/components/tariffs/TariffWorkflowDialog";

export function TariffsPage() {
  const { user } = useAuth();
  const [page, setPage] = useState(1);
  const pageSize = 10;

  // Filter States
  const [statusFilter, setStatusFilter] = useState("");
  const [contractFilter, setContractFilter] = useState("");
  const [moveTypeFilter, setMoveTypeFilter] = useState("");
  const [currencyFilter, setCurrencyFilter] = useState("");
  const [sizeFilter, setSizeFilter] = useState("");

  const {
    tariffsQuery,
    createTariff,
    updateTariff,
    deleteTariff,
    submitTariff,
    approveTariff,
    rejectTariff,
    resubmitTariff,
  } = useTariffs({
    page,
    page_size: pageSize,
    status: statusFilter,
    contract_id: contractFilter,
    move_type: moveTypeFilter,
    currency: currencyFilter,
    container_size: sizeFilter,
  });

  const { data, isLoading } = tariffsQuery;

  // Dialog States
  const [dialogOpen, setDialogOpen] = useState(false);
  const [workflowDialogOpen, setWorkflowDialogOpen] = useState(false);
  const [workflowAction, setWorkflowAction] = useState<"APPROVE" | "REJECT">("APPROVE");
  const [selectedTariff, setSelectedTariff] = useState<any>(null);

  // Retrieve Contracts list for filter dropdown options
  const { data: contractsList } = useQuery({
    queryKey: ["contracts-filter-list"],
    queryFn: async () => {
      const { data } = await axiosInstance.get("/contracts", {
        params: { page: 1, page_size: 100 },
      });
      return data.items as Contract[];
    },
  });

  const handleCreateOpen = () => {
    setSelectedTariff(null);
    setDialogOpen(true);
  };

  const handleEditOpen = (tariff: any) => {
    setSelectedTariff(tariff);
    setDialogOpen(true);
  };

  const handleWorkflowOpen = (tariff: any, action: "APPROVE" | "REJECT") => {
    setSelectedTariff(tariff);
    setWorkflowAction(action);
    setWorkflowDialogOpen(true);
  };

  const clearFilters = () => {
    setStatusFilter("");
    setContractFilter("");
    setMoveTypeFilter("");
    setCurrencyFilter("");
    setSizeFilter("");
    setPage(1);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Tariffs"
        description={
          user?.role === "VIEWER"
            ? "View active commercial logistics tariffs."
            : "Manage freight rates, validate overlap ranges, and submit approvals."
        }
        actions={
          <RoleGuard allowedRoles={["CREATOR"]}>
            <button
              onClick={handleCreateOpen}
              className="bg-primary text-primary-foreground font-semibold px-4 py-2 rounded-md hover:bg-primary/90 transition-colors flex items-center gap-2 text-sm"
            >
              <Plus className="h-4 w-4" />
              New Tariff Draft
            </button>
          </RoleGuard>
        }
      />

      {/* Filter Panel */}
      <div className="bg-white dark:bg-slate-900 border p-4 rounded-lg shadow-sm space-y-4">
        <div className="flex items-center gap-2 text-slate-700 dark:text-slate-200 text-sm font-semibold">
          <Filter className="h-4 w-4" />
          Filter Rates
        </div>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
          <div>
            <select
              value={contractFilter}
              onChange={(e) => {
                setContractFilter(e.target.value);
                setPage(1);
              }}
              className="w-full text-xs px-3 py-2 border rounded-md dark:bg-slate-800 dark:border-slate-700 dark:text-white"
            >
              <option value="">All Contracts</option>
              {contractsList?.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
          </div>

          <RoleGuard allowedRoles={["CREATOR", "APPROVER"]}>
            <div>
              <select
                value={statusFilter}
                onChange={(e) => {
                  setStatusFilter(e.target.value);
                  setPage(1);
                }}
                className="w-full text-xs px-3 py-2 border rounded-md dark:bg-slate-800 dark:border-slate-700 dark:text-white"
              >
                <option value="">All Statuses</option>
                <option value="DRAFT">DRAFT</option>
                <option value="PENDING">PENDING</option>
                <option value="APPROVED">APPROVED</option>
                <option value="REJECTED">REJECTED</option>
              </select>
            </div>
          </RoleGuard>

          <div>
            <select
              value={moveTypeFilter}
              onChange={(e) => {
                setMoveTypeFilter(e.target.value);
                setPage(1);
              }}
              className="w-full text-xs px-3 py-2 border rounded-md dark:bg-slate-800 dark:border-slate-700 dark:text-white"
            >
              <option value="">All Movements</option>
              <option value="IMPORT">IMPORT</option>
              <option value="EXPORT">EXPORT</option>
              <option value="TRANSSHIPMENT">TRANSSHIPMENT</option>
            </select>
          </div>

          <div>
            <select
              value={sizeFilter}
              onChange={(e) => {
                setSizeFilter(e.target.value);
                setPage(1);
              }}
              className="w-full text-xs px-3 py-2 border rounded-md dark:bg-slate-800 dark:border-slate-700 dark:text-white"
            >
              <option value="">All Sizes</option>
              <option value="20FT">20FT</option>
              <option value="40FT">40FT</option>
              <option value="45FT">45FT</option>
            </select>
          </div>

          <div className="flex gap-2">
            <select
              value={currencyFilter}
              onChange={(e) => {
                setCurrencyFilter(e.target.value);
                setPage(1);
              }}
              className="flex-1 text-xs px-3 py-2 border rounded-md dark:bg-slate-800 dark:border-slate-700 dark:text-white"
            >
              <option value="">All Currencies</option>
              <option value="USD">USD</option>
              <option value="EUR">EUR</option>
            </select>
            <button
              onClick={clearFilters}
              className="px-3 border rounded-md hover:bg-slate-50 dark:hover:bg-slate-800 dark:text-slate-300 text-xs font-semibold"
            >
              Reset
            </button>
          </div>
        </div>
      </div>

      {isLoading ? (
        <SkeletonTable rows={5} cols={8} />
      ) : !data || data.items.length === 0 ? (
        <EmptyState
          title="No tariffs found"
          description="No tariff rows matched your selected filters."
        />
      ) : (
        <div className="bg-white dark:bg-slate-900 border rounded-lg overflow-hidden shadow-sm">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-slate-50 dark:bg-slate-800 border-b text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                  <th className="p-4">Contract</th>
                  <th className="p-4">Size</th>
                  <th className="p-4">Move Type</th>
                  <th className="p-4">Price</th>
                  <th className="p-4">Valid From</th>
                  <th className="p-4">Valid Until</th>
                  <th className="p-4">Status</th>
                  <th className="p-4">Creator</th>
                  <th className="p-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-800 text-sm text-slate-700 dark:text-slate-300">
                {data.items.map((tariff: Tariff) => {
                  const isCreator = user?.role === "CREATOR";
                  const isApprover = user?.role === "APPROVER";
                  const canSubmit = isCreator && tariff.status === "DRAFT";
                  const canEdit = isCreator && (tariff.status === "DRAFT" || tariff.status === "REJECTED");
                  const canDelete = isCreator && tariff.status === "DRAFT";
                  const canWorkflow = isApprover && tariff.status === "PENDING" && tariff.created_by !== user.id;
                  const isOwnTariffPending = isApprover && tariff.status === "PENDING" && tariff.created_by === user.id;

                  return (
                    <tr
                      key={tariff.id}
                      className="hover:bg-slate-50/50 dark:hover:bg-slate-800/50 transition-colors"
                    >
                      <td className="p-4 font-semibold text-slate-900 dark:text-white">
                        {tariff.contract_name || "Unknown Contract"}
                      </td>
                      <td className="p-4">{tariff.container_size}</td>
                      <td className="p-4">{tariff.move_type}</td>
                      <td className="p-4 font-semibold text-slate-900 dark:text-white">
                        {formatCurrency(tariff.price, tariff.currency)}
                      </td>
                      <td className="p-4">{formatDate(tariff.valid_from)}</td>
                      <td className="p-4">{formatDate(tariff.valid_until)}</td>
                      <td className="p-4">
                        <div className="flex flex-col gap-1 items-start">
                          <TariffStatusBadge status={tariff.status} />
                          {tariff.status === "REJECTED" && tariff.rejected_reason && (
                            <span
                              title={tariff.rejected_reason}
                              className="text-[10px] text-red-500 font-medium max-w-[150px] truncate flex items-center gap-1"
                            >
                              <Info className="h-3 w-3 shrink-0" />
                              Reason: {tariff.rejected_reason}
                            </span>
                          )}
                        </div>
                      </td>
                      <td className="p-4 text-xs text-slate-500 dark:text-slate-400">
                        {tariff.creator_email || "System"}
                      </td>
                      <td className="p-4 text-right">
                        <div className="flex justify-end gap-2">
                          {/* Creator Actions */}
                          {canEdit && (
                            <button
                              onClick={() => handleEditOpen(tariff)}
                              title="Edit Tariff"
                              className="p-1 rounded-md text-slate-500 hover:bg-slate-100 hover:text-slate-800 dark:hover:bg-slate-700 dark:hover:text-white"
                            >
                              <Edit2 className="h-4 w-4" />
                            </button>
                          )}
                          {canSubmit && (
                            <button
                              onClick={() => submitTariff(tariff.id)}
                              title="Submit for Approval"
                              className="p-1 rounded-md text-blue-500 hover:bg-blue-50 hover:text-blue-700 dark:hover:bg-blue-950/20"
                            >
                              <Send className="h-4 w-4" />
                            </button>
                          )}
                          {tariff.status === "REJECTED" && isCreator && (
                            <button
                              onClick={() => resubmitTariff(tariff.id)}
                              title="Resubmit Tariff"
                              className="p-1 rounded-md text-blue-500 hover:bg-blue-50 hover:text-blue-700 dark:hover:bg-blue-950/20"
                            >
                              <RefreshCw className="h-4 w-4" />
                            </button>
                          )}
                          {canDelete && (
                            <button
                              onClick={() => deleteTariff(tariff.id)}
                              title="Delete Draft"
                              className="p-1 rounded-md text-slate-500 hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-950/20"
                            >
                              <Trash2 className="h-4 w-4" />
                            </button>
                          )}

                          {/* Approver Actions */}
                          {canWorkflow && (
                            <>
                              <button
                                onClick={() => handleWorkflowOpen(tariff, "APPROVE")}
                                title="Approve"
                                className="p-1 rounded-md text-emerald-500 hover:bg-emerald-50 hover:text-emerald-700 dark:hover:bg-emerald-950/20"
                              >
                                <Check className="h-4 w-4" />
                              </button>
                              <button
                                onClick={() => handleWorkflowOpen(tariff, "REJECT")}
                                title="Reject"
                                className="p-1 rounded-md text-red-500 hover:bg-red-50 hover:text-red-700 dark:hover:bg-red-950/20"
                              >
                                <X className="h-4 w-4" />
                              </button>
                            </>
                          )}

                          {/* Approver Self-Approval Prevention Label */}
                          {isOwnTariffPending && (
                            <span className="text-[10px] bg-slate-100 border text-slate-500 px-2 py-0.5 rounded font-bold uppercase tracking-wider">
                              Own Tariff
                            </span>
                          )}

                          {/* Default view-only info icon for non-actionable rows */}
                          {!canEdit && !canSubmit && !canDelete && !canWorkflow && (
                            <div className="p-1 text-slate-400 cursor-default">
                              <Eye className="h-4 w-4" />
                            </div>
                          )}
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <div className="bg-slate-50 dark:bg-slate-800 p-4 border-t flex items-center justify-between">
            <span className="text-xs text-muted-foreground">
              Showing {(page - 1) * pageSize + 1} to{" "}
              {Math.min(page * pageSize, data.total)} of {data.total} entries
            </span>
            <div className="flex gap-2">
              <button
                disabled={page <= 1}
                onClick={() => setPage(page - 1)}
                className="p-2 border rounded bg-white hover:bg-slate-50 disabled:opacity-50 text-slate-600 dark:bg-slate-900 dark:border-slate-700 dark:text-slate-300"
              >
                <ChevronLeft className="h-4 w-4" />
              </button>
              <button
                disabled={page >= data.pages}
                onClick={() => setPage(page + 1)}
                className="p-2 border rounded bg-white hover:bg-slate-50 disabled:opacity-50 text-slate-600 dark:bg-slate-900 dark:border-slate-700 dark:text-slate-300"
              >
                <ChevronRight className="h-4 w-4" />
              </button>
            </div>
          </div>
        </div>
      )}

      {dialogOpen && (
        <TariffDialog
          tariff={selectedTariff}
          open={dialogOpen}
          onClose={() => setDialogOpen(false)}
          onCreate={createTariff}
          onUpdate={updateTariff}
        />
      )}

      {workflowDialogOpen && selectedTariff && (
        <TariffWorkflowDialog
          tariff={selectedTariff}
          action={workflowAction}
          open={workflowDialogOpen}
          onClose={() => setWorkflowDialogOpen(false)}
          onConfirmApprove={approveTariff}
          onConfirmReject={async (id, reason) => {
            await rejectTariff({ id, rejected_reason: reason });
          }}
        />
      )}
    </div>
  );
}
