// the backend mounts the telemetry WebSocket at the root, outside the
// versioned /api/v1 prefix (see backend/app/routes/ws.py), next to / and /status.
import { API_BASE_URL } from './apiBase.ts';

export const TELEMETRY_WS_PATH = '/ws/telemetry';

export function buildTelemetryWsUrl(
  deviceId: string,
  token: string,
  base: string = API_BASE_URL,
): string {
  // swap the scheme so the WS connection uses the same host/port as the REST API.
  // http becomes ws and https becomes wss.
  const wsBase = base.replace(/\/+$/, '').replace(/^http/, 'ws');
  return `${wsBase}${TELEMETRY_WS_PATH}/${encodeURIComponent(deviceId)}?token=${encodeURIComponent(token)}`;
}
