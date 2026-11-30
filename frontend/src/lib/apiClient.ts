import { env } from '@/lib/env';

export interface ApiErrorPayload {
  detail?: string;
}

export class ApiError extends Error {
  public readonly status: number;
  public readonly detail: string;

  constructor(status: number, detail: string) {
    super(detail);
    this.name = 'ApiError';
    this.status = status;
    this.detail = detail;
  }
}

export interface RequestOptions {
  headers?: HeadersInit;
  signal?: AbortSignal;
}

export interface ApiClientConfig {
  baseUrl: string;
}

function buildUrl(baseUrl: string, path: string): string {
  const normalizedPath = path.startsWith('/') ? path : `/${path}`;
  return `${baseUrl}${normalizedPath}`;
}

async function parseErrorDetail(response: Response): Promise<string> {
  try {
    const data = (await response.json()) as ApiErrorPayload;
    if (typeof data.detail === 'string' && data.detail.length > 0) {
      return data.detail;
    }
  } catch {
    // Non-JSON error body; fall back to HTTP status text.
  }

  return response.statusText || `Request failed with status ${response.status}`;
}

export function createApiClient(config: ApiClientConfig) {
  async function request<T>(
    method: string,
    path: string,
    body?: unknown,
    options?: RequestOptions,
  ): Promise<T> {
    const headers = new Headers(options?.headers);
    headers.set('Accept', 'application/json');

    if (body !== undefined && !headers.has('Content-Type')) {
      headers.set('Content-Type', 'application/json');
    }

    const response = await fetch(buildUrl(config.baseUrl, path), {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
      signal: options?.signal,
    });

    if (!response.ok) {
      const detail = await parseErrorDetail(response);
      throw new ApiError(response.status, detail);
    }

    if (response.status === 204) {
      return undefined as T;
    }

    return (await response.json()) as T;
  }

  return {
    baseUrl: config.baseUrl,
    get: <T>(path: string, options?: RequestOptions): Promise<T> =>
      request<T>('GET', path, undefined, options),
    post: <T>(path: string, body?: unknown, options?: RequestOptions): Promise<T> =>
      request<T>('POST', path, body, options),
    patch: <T>(path: string, body?: unknown, options?: RequestOptions): Promise<T> =>
      request<T>('PATCH', path, body, options),
    delete: <T>(path: string, options?: RequestOptions): Promise<T> =>
      request<T>('DELETE', path, undefined, options),
  };
}

export const apiClient = createApiClient({
  baseUrl: env.apiBaseUrl,
});
