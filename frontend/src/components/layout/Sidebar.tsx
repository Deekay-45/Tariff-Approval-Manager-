import { Link, useNavigate, useLocation } from "react-router-dom";
import { useAuth } from "@/store/authStore";
import { LayoutDashboard, FileSpreadsheet, Percent, LogOut } from "lucide-react";
import { cn } from "@/lib/utils";

export function Sidebar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  const navItems = [
    {
      label: "Dashboard",
      path: "/dashboard",
      icon: LayoutDashboard,
      roles: ["APPROVER"],
    },
    {
      label: "Contracts",
      path: "/contracts",
      icon: FileSpreadsheet,
      roles: ["CREATOR", "APPROVER", "VIEWER"],
    },
    {
      label: "Tariffs",
      path: "/tariffs",
      icon: Percent,
      roles: ["CREATOR", "APPROVER", "VIEWER"],
    },
  ];

  const visibleItems = navItems.filter((item) => user && item.roles.includes(user.role));

  return (
    <aside className="w-64 bg-slate-900 text-slate-100 flex flex-col h-full border-r border-slate-800">
      <div className="p-6 border-b border-slate-800 flex items-center gap-3">
        <div className="bg-primary text-primary-foreground p-2 rounded-md font-bold tracking-wider">
          TAM
        </div>
        <div>
          <h1 className="font-semibold text-sm leading-tight text-white">Tariff Approval</h1>
          <span className="text-xs text-slate-400">Enterprise Logistics</span>
        </div>
      </div>

      <nav className="flex-1 px-4 py-6 space-y-1">
        {visibleItems.map((item) => {
          const isActive = location.pathname.startsWith(item.path);
          const Icon = item.icon;
          return (
            <Link
              key={item.path}
              to={item.path}
              className={cn(
                "flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium transition-colors",
                isActive
                  ? "bg-primary text-primary-foreground"
                  : "text-slate-300 hover:bg-slate-800 hover:text-white"
              )}
            >
              <Icon className="h-4 w-4" />
              {item.label}
            </Link>
          );
        })}
      </nav>

      <div className="p-4 border-t border-slate-800">
        <button
          onClick={handleLogout}
          className="flex w-full items-center gap-3 px-3 py-2 rounded-md text-sm font-medium text-slate-400 hover:bg-red-950/20 hover:text-red-400 transition-colors"
        >
          <LogOut className="h-4 w-4" />
          Logout
        </button>
      </div>
    </aside>
  );
}
