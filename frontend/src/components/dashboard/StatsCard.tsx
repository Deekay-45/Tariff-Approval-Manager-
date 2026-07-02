interface StatsCardProps {
  title: string;
  value: string | number;
  description?: string;
  icon?: React.ComponentType<{ className?: string }>;
  className?: string;
}

export function StatsCard({ title, value, description, icon: Icon, className = "" }: StatsCardProps) {
  return (
    <div className={`bg-white dark:bg-slate-900 border rounded-lg p-6 shadow-sm flex items-center justify-between ${className}`}>
      <div className="space-y-1">
        <span className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">
          {title}
        </span>
        <div className="text-2xl font-bold text-slate-900 dark:text-slate-100">
          {value}
        </div>
        {description && (
          <p className="text-xs text-muted-foreground">
            {description}
          </p>
        )}
      </div>
      {Icon && (
        <div className="p-3 bg-slate-50 dark:bg-slate-800 rounded-full text-slate-500">
          <Icon className="h-6 w-6" />
        </div>
      )}
    </div>
  );
}
