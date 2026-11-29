import type {
  BackendFleetResponse,
  BackendVehicle,
  BackendVehicleHistoryResponse,
  BackendAlertsResponse,
  BackendHealthResponse,
} from '../types/athenaApi';

const API_BASE_URL = (
  import.meta.env.VITE_ATHENA_API_BASE_URL ?? ''
).trim().replace(/\/+$/, '');

async function fetchJson<T>(path: string): Promise<T> {
  if (!API_BASE_URL) {
    throw new Error(
      'Athena API URL is missing. Set VITE_ATHENA_API_BASE_URL in .env.local.'
    );
  }

  let response: Response;

  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      headers: {
        "bypass-tunnel-reminder": "true",
      },
    });
  } catch {
    throw new Error(
      'Cannot reach the Athena backend. Check that the FastAPI server is running at the configured URL.'
    );
  }

  if (!response.ok) {
    const detail = await response.text().catch(() => '');
    throw new Error(
      `Athena API error: ${response.status} ${response.statusText}${detail ? ` — ${detail}` : ''}`
    );
  }

  return (await response.json()) as T;
}

export function fetchBackendHealth(): Promise<BackendHealthResponse> {
  return fetchJson<BackendHealthResponse>('/api/health');
}

export function fetchBackendFleet(): Promise<BackendFleetResponse> {
  return fetchJson<BackendFleetResponse>('/api/fleet');
}

export function fetchBackendVehicle(
  assetId: string
): Promise<BackendVehicle> {
  return fetchJson<BackendVehicle>(
    `/api/vehicles/${encodeURIComponent(assetId)}`
  );
}

export function fetchBackendVehicleHistory(
  assetId: string,
  limit = 100
): Promise<BackendVehicleHistoryResponse> {
  const safeLimit = Math.min(5000, Math.max(1, Math.floor(limit)));

  return fetchJson<BackendVehicleHistoryResponse>(
    `/api/vehicles/${encodeURIComponent(assetId)}/history?limit=${safeLimit}`
  );
}

export function fetchBackendAlerts(
  options: {
    assetId?: string;
    eventType?: string;
    severity?: string;
    limit?: number;
  } = {}
): Promise<BackendAlertsResponse> {
  const params = new URLSearchParams();

  if (options.assetId) params.set('asset_id', options.assetId);
  if (options.eventType) params.set('event_type', options.eventType);
  if (options.severity) params.set('severity', options.severity);

  const safeLimit = Math.min(
    5000,
    Math.max(1, Math.floor(options.limit ?? 500))
  );

  params.set('limit', String(safeLimit));

  return fetchJson<BackendAlertsResponse>(
    `/api/alerts?${params.toString()}`
  );
}
