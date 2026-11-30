import { useQuery } from '@tanstack/react-query';
import { apiClient, isAbortError } from '@/lib/apiClient';

export interface BackendHealthResponse {
  status: 'ok' | 'degraded';
  service: string;
  version: string;
  database: 'connected' | 'error';
  timestamp: string;
}

export function useBackendHealth() {
  const query = useQuery<BackendHealthResponse>({
    queryKey: ['backend', 'health'],
    queryFn: ({ signal }) =>
      apiClient.get<BackendHealthResponse>('/health', { signal }),
    retry: false,
    refetchOnWindowFocus: false,
    staleTime: 15_000,
  });

  const isAborted = isAbortError(query.error);

  return {
    ...query,
    error: isAborted ? null : query.error,
    isError: query.isError && !isAborted,
  };
}
