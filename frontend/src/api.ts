export class ApiError extends Error { constructor(public readonly status: number, message: string) { super(message); } }
export async function apiRequest<T>(path: string, init?: RequestInit, configuredBaseUrl = import.meta.env.VITE_API_BASE_URL as string | undefined): Promise<T> {
  const baseUrl = configuredBaseUrl;
  if (!baseUrl) throw new ApiError(0, 'Backend API is not configured for this environment.');
  const response = await fetch(`${baseUrl.replace(/\/$/, '')}/${path.replace(/^\//, '')}`, { ...init, headers: { Accept: 'application/json', ...init?.headers } });
  if (!response.ok) { const message = response.status === 401 ? 'Authentication is required.' : response.status === 403 ? 'You are not authorized for this request.' : response.status >= 400 && response.status < 500 ? 'The request could not be accepted.' : 'The backend is unavailable.'; throw new ApiError(response.status, message); }
  return response.json() as Promise<T>;
}
