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

export class RequestAbortedError extends Error {
  constructor(message = 'Request was aborted') {
    super(message);
    this.name = 'AbortError';
  }
}

export function isAbortError(error: unknown): boolean {
  if (error instanceof RequestAbortedError) {
    return true;
  }
  if (error instanceof DOMException && error.name === 'AbortError') {
    return true;
  }
  if (error instanceof Error && error.name === 'AbortError') {
    return true;
  }
  return false;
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

async function parseErrorDetail(
  response: Response,
  signal?: AbortSignal,
): Promise<string> {
  try {
    const data = (await response.json()) as ApiErrorPayload;
    if (typeof data.detail === 'string' && data.detail.length > 0) {
      return data.detail;
    }
  } catch (error) {
    if (signal?.aborted || isAbortError(error)) {
      throw new RequestAbortedError();
    }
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
    if (options?.signal?.aborted) {
      throw new RequestAbortedError();
    }

    const headers = new Headers(options?.headers);
    headers.set('Accept', 'application/json');

    if (body !== undefined && !headers.has('Content-Type')) {
      headers.set('Content-Type', 'application/json');
    }

    let response: Response;
    try {
      response = await fetch(buildUrl(config.baseUrl, path), {
        method,
        headers,
        body: body !== undefined ? JSON.stringify(body) : undefined,
        signal: options?.signal,
      });
    } catch (error) {
      if (options?.signal?.aborted || isAbortError(error)) {
        throw new RequestAbortedError();
      }
      throw error;
    }

    if (options?.signal?.aborted) {
      throw new RequestAbortedError();
    }

    if (!response.ok) {
      const detail = await parseErrorDetail(response, options?.signal);
      throw new ApiError(response.status, detail);
    }

    if (response.status === 204) {
      return undefined as T;
    }

    try {
      return (await response.json()) as T;
    } catch (error) {
      if (options?.signal?.aborted || isAbortError(error)) {
        throw new RequestAbortedError();
      }
      throw error;
    }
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
