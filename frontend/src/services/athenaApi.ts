import {
  SAMPLE_ALERT_CENTER,
  SAMPLE_FLEET_OVERVIEW,
} from '../data/sampleAthenaData';
import type {
  AlertCenterPayload,
  AlertLifecycleStatus,
  FleetOverviewPayload,
  VehicleRecord,
} from '../types/athena';

/**
 * Athena REST API Adapter
 * ---------------------------------------------------------------------------
 * Configured via VITE_ATHENA_API_BASE_URL to consume Athena's existing Python
 * REST API endpoints:
 *   GET   /api/v1/fleet/overview
 *   GET   /api/v1/vehicles/:vehicleId
 *   GET   /api/v1/alerts
 *   PATCH /api/v1/alerts/:alertId
 *
 * When VITE_ATHENA_API_BASE_URL is unset, returns the clearly labelled static
 * prototype sample dataset without fabricating telemetry or scoring logic.
 */

const API_BASE_URL = (import.meta.env.VITE_ATHENA_API_BASE_URL ?? '').trim().replace(/\/+$/, '');

export const isLiveApiConfigured = API_BASE_URL.length > 0;

async function fetchJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers ?? {}),
    },
  });

  if (!response.ok) {
    throw new Error(`Athena API request failed (${response.status} ${response.statusText})`);
  }

  return (await response.json()) as T;
}

export async function fetchFleetOverview(): Promise<FleetOverviewPayload> {
  if (isLiveApiConfigured) {
    return fetchJson<FleetOverviewPayload>('/api/v1/fleet/overview');
  }
  return structuredClone(SAMPLE_FLEET_OVERVIEW);
}

export async function fetchVehicleById(vehicleId: string): Promise<VehicleRecord | null> {
  if (isLiveApiConfigured) {
    return fetchJson<VehicleRecord>(`/api/v1/vehicles/${encodeURIComponent(vehicleId)}`);
  }
  const match = SAMPLE_FLEET_OVERVIEW.vehicles.find((v) => v.vehicleId === vehicleId);
  return match ? structuredClone(match) : null;
}

export async function fetchAlertCenter(): Promise<AlertCenterPayload> {
  if (isLiveApiConfigured) {
    return fetchJson<AlertCenterPayload>('/api/v1/alerts');
  }
  return structuredClone(SAMPLE_ALERT_CENTER);
}

export async function updateAlertLifecycleStatus(
  alertId: string,
  nextStatus: AlertLifecycleStatus
): Promise<{ alertId: string; lifecycleStatus: AlertLifecycleStatus; persisted: boolean }> {
  if (isLiveApiConfigured) {
    await fetchJson(`/api/v1/alerts/${encodeURIComponent(alertId)}`, {
      method: 'PATCH',
      body: JSON.stringify({ lifecycleStatus: nextStatus }),
    });
    return { alertId, lifecycleStatus: nextStatus, persisted: true };
  }
  return { alertId, lifecycleStatus: nextStatus, persisted: false };
}
