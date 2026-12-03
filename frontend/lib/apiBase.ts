const LOCAL_API_URL = 'http://localhost:8000';

export function resolveApiBaseUrl(configuredUrl: string | undefined): string {
  return (configuredUrl?.trim() || LOCAL_API_URL).replace(/\/+$/, '');
}

export const API_BASE_URL = resolveApiBaseUrl(process.env.NEXT_PUBLIC_API_URL);
