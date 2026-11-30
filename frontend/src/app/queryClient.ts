import { QueryClient } from '@tanstack/react-query';
import { isAbortError } from '@/lib/apiClient';

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      retry: (failureCount, error) => !isAbortError(error) && failureCount < 1,
      refetchOnWindowFocus: false,
    },
  },
});
