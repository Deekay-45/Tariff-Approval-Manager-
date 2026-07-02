import { Link } from "react-router-dom";
import { AlertTriangle } from "lucide-react";

export function NotFoundPage() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-slate-50 dark:bg-slate-950 p-4">
      <div className="max-w-md text-center p-8 bg-white dark:bg-slate-900 border rounded-lg shadow-sm">
        <AlertTriangle className="h-12 w-12 text-amber-500 mx-auto mb-4" />
        <h1 className="text-3xl font-extrabold text-slate-900 dark:text-white">404 - Not Found</h1>
        <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
          The page you are looking for does not exist or has been moved.
        </p>
        <Link
          to="/contracts"
          className="mt-6 inline-block bg-primary text-primary-foreground font-semibold px-6 py-2 rounded-md hover:bg-primary/90 transition-colors text-sm"
        >
          Return to Dashboard
        </Link>
      </div>
    </div>
  );
}
