import { describe, expect, it, vi } from 'vitest';
import { ApiError, apiRequest } from './api';
describe('API client errors', () => {
  it('returns JSON for a configured successful request', async () => { vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('{"ok":true}', { status: 200 }))); await expect(apiRequest<{ok:boolean}>('/health', undefined, 'http://localhost:8000')).resolves.toEqual({ ok: true }); });
  it.each([[401, 'Authentication is required.'], [403, 'You are not authorized for this request.'], [422, 'The request could not be accepted.']])('maps HTTP %s consistently', async (status, message) => { vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status }))); await expect(apiRequest('/health', undefined, 'http://localhost:8000')).rejects.toMatchObject({ status, message }); });
  it('fails clearly when the backend is not configured', async () => { vi.stubEnv('VITE_API_BASE_URL', ''); await expect(apiRequest('/health')).rejects.toEqual(new ApiError(0, 'Backend API is not configured for this environment.')); });
});
