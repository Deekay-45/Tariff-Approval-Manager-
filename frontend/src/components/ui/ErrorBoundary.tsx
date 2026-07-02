import { Component, ErrorInfo, ReactNode } from "react";
import { PageHeader } from "./PageHeader";

interface Props {
  children: ReactNode;
  fallback?: ReactNode;
}

interface State {
  hasError: boolean;
  error: Error | null;
}

export class ErrorBoundary extends Component<Props, State> {
  public state: State = {
    hasError: false,
    error: null,
  };

  public static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  public componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error("Uncaught error:", error, errorInfo);
  }

  public render() {
    if (this.state.hasError) {
      if (this.props.fallback) {
        return this.props.fallback;
      }

      return (
        <div className="p-8 border border-red-200 rounded-lg bg-red-50 text-red-900 dark:bg-red-950/20 dark:text-red-400 dark:border-red-950">
          <PageHeader title="Something went wrong" />
          <p className="text-sm">
            An unexpected error occurred in the user interface. Please try reloading the page.
          </p>
          {this.state.error && (
            <pre className="mt-4 p-4 bg-slate-900 text-slate-100 rounded text-xs overflow-auto">
              {this.state.error.message}
            </pre>
          )}
          <button
            onClick={() => window.location.reload()}
            className="mt-4 bg-primary text-primary-foreground px-4 py-2 rounded-md text-sm font-semibold hover:opacity-90"
          >
            Reload Page
          </button>
        </div>
      );
    }

    return this.props.children;
  }
}
