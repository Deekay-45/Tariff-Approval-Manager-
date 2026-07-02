import { QueryClient } from "@tanstack/react-query";

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false, // Prevents aggressive background refetching in enterprise apps
      retry: 1, // Minimize retry attempts to keep UI responsive
      staleTime: 5000, // 5 seconds stale window
    },
  },
});
