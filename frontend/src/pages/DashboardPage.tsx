import { useDashboard } from "@/hooks/useDashboard";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatsCard } from "@/components/dashboard/StatsCard";
import { TariffBarChart } from "@/components/dashboard/TariffBarChart";
import { MoveTypePieChart } from "@/components/dashboard/MoveTypePieChart";
import { RecentActivity } from "@/components/dashboard/RecentActivity";
import { formatCurrency } from "@/lib/utils";
import { useTariffs } from "@/hooks/useTariffs";
import { useAuth } from "@/store/authStore";
import { Navigate, Link } from "react-router-dom";
import {
  FileSpreadsheet,
  Percent,
  Clock,
  CheckCircle,
  XCircle,
  HelpCircle,
  Check,
  X,
  FileText,
} from "lucide-react";
import { useState } from "react";
import { TariffWorkflowDialog } from "@/components/tariffs/TariffWorkflowDialog";

export function DashboardPage() {
  const { user } = useAuth();
  const isApprover = user?.role === "APPROVER";

  // Redirect non-approvers away from this page
  if (!isApprover) {
    return <Navigate to="/contracts" replace />;
  }

  const { dashboardQuery } = useDashboard();
  const { data, isLoading } = dashboardQuery;
  const { approveTariff, rejectTariff } = useTariffs();

  // Workflow Dialog State
  const [workflowDialogOpen, setWorkflowDialogOpen] = useState(false);
  const [selectedTariff, setSelectedTariff] = useState<any>(null);
  const [workflowAction, setWorkflowAction] = useState<"APPROVE" | "REJECT">("APPROVE");

  const handleWorkflowOpen = (tariff: any, action: "APPROVE" | "REJECT") => {
    // Map dashboard pending format to generic tariff structure expected by dialog
    const fullTariffFormat = {
      ...tariff,
      created_by: tariff.creator_email, // Approximate for self-approval visual checks
    };
    setSelectedTariff(fullTariffFormat);
    setWorkflowAction(action);
    setWorkflowDialogOpen(true);
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-[500px]">
        <div className="text-center space-y-2">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary mx-auto" />
          <span className="text-sm text-slate-500">Loading dashboard data...</span>
        </div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="p-8 border rounded-lg bg-white text-center text-slate-500">
        Could not retrieve dashboard statistics.
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <PageHeader
        title="Dashboard"
        description="Approver control center. Analyze metrics, verify workflow states, and process pending tariffs."
      />

      {/* Metrics Row */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatsCard
          title="Total Contracts"
          value={data.total_contracts}
          icon={FileSpreadsheet}
        />
        <StatsCard
          title="Total Tariffs"
          value={data.total_tariffs}
          icon={Percent}
        />
        <StatsCard
          title="Average Approved Price"
          value={data.average_price ? formatCurrency(data.average_price) : "-"}
          icon={FileText}
        />
        <StatsCard
          title="Pending Approvals"
          value={data.status_breakdown.PENDING}
          icon={Clock}
          className="border-amber-200 bg-amber-50/10"
        />
      </div>

      {/* Workflow Status Details */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="border rounded-md p-4 bg-white dark:bg-slate-900 flex items-center gap-3">
          <HelpCircle className="h-8 w-8 text-slate-400" />
          <div>
            <div className="text-xs text-muted-foreground uppercase font-semibold">Drafts</div>
            <div className="text-xl font-bold">{data.status_breakdown.DRAFT}</div>
          </div>
        </div>
        <div className="border rounded-md p-4 bg-white dark:bg-slate-900 flex items-center gap-3">
          <Clock className="h-8 w-8 text-amber-500" />
          <div>
            <div className="text-xs text-muted-foreground uppercase font-semibold">Pending</div>
            <div className="text-xl font-bold">{data.status_breakdown.PENDING}</div>
          </div>
        </div>
        <div className="border rounded-md p-4 bg-white dark:bg-slate-900 flex items-center gap-3">
          <CheckCircle className="h-8 w-8 text-emerald-500" />
          <div>
            <div className="text-xs text-muted-foreground uppercase font-semibold">Approved</div>
            <div className="text-xl font-bold">{data.status_breakdown.APPROVED}</div>
          </div>
        </div>
        <div className="border rounded-md p-4 bg-white dark:bg-slate-900 flex items-center gap-3">
          <XCircle className="h-8 w-8 text-red-500" />
          <div>
            <div className="text-xs text-muted-foreground uppercase font-semibold">Rejected</div>
            <div className="text-xl font-bold">{data.status_breakdown.REJECTED}</div>
          </div>
        </div>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="border rounded-lg p-6 bg-white dark:bg-slate-900 shadow-sm space-y-4">
          <h3 className="text-sm font-semibold text-slate-700 dark:text-slate-300 uppercase tracking-wider">
            Move Type Distribution
          </h3>
          <TariffBarChart data={data.move_type_breakdown} />
        </div>

        <div className="border rounded-lg p-6 bg-white dark:bg-slate-900 shadow-sm space-y-4">
          <h3 className="text-sm font-semibold text-slate-700 dark:text-slate-300 uppercase tracking-wider">
            Currency Split
          </h3>
          <MoveTypePieChart data={data.currency_breakdown} />
        </div>
      </div>

      {/* List Layout (Pending & Activity) */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Pending Approvals Table */}
        <div className="md:col-span-2 border rounded-lg bg-white dark:bg-slate-900 shadow-sm flex flex-col overflow-hidden">
          <div className="p-4 border-b bg-slate-50 dark:bg-slate-800/50 flex justify-between items-center">
            <h3 className="text-sm font-semibold text-slate-700 dark:text-slate-300 uppercase tracking-wider">
              Awaiting Approvals ({data.pending_approvals.length})
            </h3>
            <Link
              to="/tariffs?status=PENDING"
              className="text-xs font-semibold text-primary hover:underline"
            >
              View All Pending
            </Link>
          </div>
          <div className="flex-1 overflow-x-auto">
            {data.pending_approvals.length === 0 ? (
              <div className="text-center p-8 text-sm text-slate-400">
                Excellent! All submissions have been processed.
              </div>
            ) : (
              <table className="w-full text-left border-collapse text-sm">
                <thead>
                  <tr className="bg-slate-100/50 border-b text-[10px] uppercase font-bold text-slate-500">
                    <th className="p-3">Contract</th>
                    <th className="p-3">Move</th>
                    <th className="p-3">Price</th>
                    <th className="p-3 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y text-slate-600 dark:text-slate-400">
                  {data.pending_approvals.map((tariff) => (
                    <tr key={tariff.id} className="hover:bg-slate-50/50">
                      <td className="p-3 font-semibold text-slate-800 dark:text-slate-200">
                        {tariff.contract_name}
                      </td>
                      <td className="p-3">
                        {tariff.container_size} {tariff.move_type}
                      </td>
                      <td className="p-3 font-medium text-slate-800 dark:text-slate-200">
                        {formatCurrency(tariff.price, tariff.currency)}
                      </td>
                      <td className="p-3 text-right">
                        <div className="flex justify-end gap-1.5">
                          <button
                            onClick={() => handleWorkflowOpen(tariff, "APPROVE")}
                            title="Approve"
                            className="p-1 rounded text-emerald-600 hover:bg-emerald-50"
                          >
                            <Check className="h-4 w-4" />
                          </button>
                          <button
                            onClick={() => handleWorkflowOpen(tariff, "REJECT")}
                            title="Reject"
                            className="p-1 rounded text-red-600 hover:bg-red-50"
                          >
                            <X className="h-4 w-4" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>

        {/* Recent Activity Feed */}
        <div className="border rounded-lg bg-white dark:bg-slate-900 shadow-sm flex flex-col overflow-hidden">
          <div className="p-4 border-b bg-slate-50 dark:bg-slate-800/50">
            <h3 className="text-sm font-semibold text-slate-700 dark:text-slate-300 uppercase tracking-wider">
              Recent Activity
            </h3>
          </div>
          <div className="p-4 flex-1 overflow-y-auto max-h-[300px]">
            <RecentActivity activities={data.recent_activity} />
          </div>
        </div>
      </div>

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
