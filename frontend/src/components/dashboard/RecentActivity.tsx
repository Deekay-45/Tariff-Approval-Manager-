import { formatDate, formatCurrency } from "@/lib/utils";
import { TariffStatusBadge } from "@/components/tariffs/TariffStatusBadge";

interface RecentActivityProps {
  activities: Array<{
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

export function RecentActivity({ activities }: RecentActivityProps) {
  if (activities.length === 0) {
    return (
      <div className="text-sm text-slate-500 text-center py-6 dark:text-slate-400">
        No recent updates or activity.
      </div>
    );
  }

  return (
    <div className="divide-y divide-slate-100 dark:divide-slate-800">
      {activities.map((act) => (
        <div key={act.id} className="py-3 flex items-center justify-between text-sm">
          <div className="space-y-1">
            <div className="font-semibold text-slate-900 dark:text-white">
              {act.contract_name}
            </div>
            <div className="text-xs text-slate-500 dark:text-slate-400">
              {act.container_size} • {act.move_type} •{" "}
              {formatCurrency(act.price, act.currency)}
            </div>
          </div>
          <div className="flex flex-col items-end gap-1.5">
            <TariffStatusBadge status={act.status as any} />
            <span className="text-[10px] text-slate-400">
              {formatDate(act.updated_at)}
            </span>
          </div>
        </div>
      ))}
    </div>
  );
}
