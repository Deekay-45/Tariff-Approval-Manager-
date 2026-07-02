import { useState } from "react";
import { useContracts } from "@/hooks/useContracts";
import { PageHeader } from "@/components/ui/PageHeader";
import { SkeletonTable } from "@/components/ui/SkeletonTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { formatDate } from "@/lib/utils";
import { Plus, Search, ChevronLeft, ChevronRight, Edit2, Trash2 } from "lucide-react";
import { useAuth } from "@/store/authStore";
import { RoleGuard } from "@/components/auth/RoleGuard";
import { Contract } from "@/types";

// Dialog Components
import { ContractDialog } from "@/components/contracts/ContractDialog";
import { ContractDeleteDialog } from "@/components/contracts/ContractDeleteDialog";

export function ContractsPage() {
  const { user } = useAuth();
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const pageSize = 10;

  const { contractsQuery, createContract, updateContract, deleteContract } = useContracts({
    page,
    page_size: pageSize,
    search: debouncedSearch,
  });

  const { data, isLoading } = contractsQuery;

  // Dialog State
  const [dialogOpen, setDialogOpen] = useState(false);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [selectedContract, setSelectedContract] = useState<Contract | null>(null);

  // Debounce search input
  const handleSearchChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setSearch(e.target.value);
    // Simple fast debounce helper
    const timer = setTimeout(() => {
      setDebouncedSearch(e.target.value);
      setPage(1); // Reset page to first page
    }, 300);
    return () => clearTimeout(timer);
  };

  const handleCreateOpen = () => {
    setSelectedContract(null);
    setDialogOpen(true);
  };

  const handleEditOpen = (contract: Contract) => {
    setSelectedContract(contract);
    setDialogOpen(true);
  };

  const handleDeleteOpen = (contract: Contract) => {
    setSelectedContract(contract);
    setDeleteDialogOpen(true);
  };

  const hasMutationsPermission = user?.role === "CREATOR" || user?.role === "APPROVER";

  return (
    <div className="space-y-6">
      <PageHeader
        title="Contracts"
        description="Manage commercial agreements defining active periods for tariffs."
        actions={
          <RoleGuard allowedRoles={["CREATOR", "APPROVER"]}>
            <button
              onClick={handleCreateOpen}
              className="bg-primary text-primary-foreground font-semibold px-4 py-2 rounded-md hover:bg-primary/90 transition-colors flex items-center gap-2 text-sm"
            >
              <Plus className="h-4 w-4" />
              New Contract
            </button>
          </RoleGuard>
        }
      />

      <div className="flex items-center gap-3 bg-white dark:bg-slate-900 border p-4 rounded-lg">
        <Search className="h-5 w-5 text-slate-400" />
        <input
          type="text"
          value={search}
          onChange={handleSearchChange}
          placeholder="Search contracts by name..."
          className="flex-1 bg-transparent border-none outline-none focus:ring-0 text-sm text-slate-800 dark:text-slate-100"
        />
      </div>

      {isLoading ? (
        <SkeletonTable rows={5} cols={4} />
      ) : !data || data.items.length === 0 ? (
        <EmptyState
          title="No contracts found"
          description={
            debouncedSearch
              ? "No contracts matched your search query."
              : "No contracts exist in the system yet."
          }
          action={
            !debouncedSearch && hasMutationsPermission ? (
              <button
                onClick={handleCreateOpen}
                className="bg-primary text-primary-foreground px-4 py-2 rounded-md text-sm font-semibold hover:opacity-90"
              >
                Create a contract
              </button>
            ) : undefined
          }
        />
      ) : (
        <div className="bg-white dark:bg-slate-900 border rounded-lg overflow-hidden shadow-sm">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-slate-50 dark:bg-slate-800 border-b text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                  <th className="p-4 font-semibold">Contract Name</th>
                  <th className="p-4 font-semibold">Valid From</th>
                  <th className="p-4 font-semibold">Valid Until</th>
                  {hasMutationsPermission && <th className="p-4 font-semibold text-right">Actions</th>}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
                {data.items.map((contract: Contract) => (
                  <tr
                    key={contract.id}
                    className="hover:bg-slate-50/50 dark:hover:bg-slate-800/50 transition-colors text-sm text-slate-700 dark:text-slate-300"
                  >
                    <td className="p-4 font-semibold text-slate-900 dark:text-white">
                      {contract.name}
                    </td>
                    <td className="p-4">{formatDate(contract.valid_from)}</td>
                    <td className="p-4">{formatDate(contract.valid_until)}</td>
                    {hasMutationsPermission && (
                      <td className="p-4 text-right">
                        <div className="flex justify-end gap-2">
                          <button
                            onClick={() => handleEditOpen(contract)}
                            title="Edit Contract"
                            className="p-1 rounded-md text-slate-500 hover:bg-slate-100 hover:text-slate-800 dark:hover:bg-slate-700 dark:hover:text-white"
                          >
                            <Edit2 className="h-4 w-4" />
                          </button>
                          <button
                            onClick={() => handleDeleteOpen(contract)}
                            title="Delete Contract"
                            className="p-1 rounded-md text-slate-500 hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-950/20"
                          >
                            <Trash2 className="h-4 w-4" />
                          </button>
                        </div>
                      </td>
                    )}
                  </tr>
                ))}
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
        <ContractDialog
          contract={selectedContract}
          open={dialogOpen}
          onClose={() => setDialogOpen(false)}
          onCreate={createContract}
          onUpdate={updateContract}
        />
      )}

      {deleteDialogOpen && selectedContract && (
        <ContractDeleteDialog
          contract={selectedContract}
          open={deleteDialogOpen}
          onClose={() => setDeleteDialogOpen(false)}
          onConfirm={async () => {
            await deleteContract(selectedContract.id);
            setDeleteDialogOpen(false);
          }}
        />
      )}
    </div>
  );
}
