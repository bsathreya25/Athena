export type BackendHealthStatus =
  | 'HEALTHY'
  | 'WARNING'
  | 'CRITICAL'
  | 'DATA_INVALID';

export type BackendSeverity = 'CRITICAL' | 'WARNING' | 'INFO';

export type BackendAlertEventType = 'NEW' | 'RESOLVED';

export interface BackendIssue {
  severity: BackendSeverity;
  message: string;
}

export interface BackendEngineTelemetry {
  engine_rpm?: number;
  engine_load_pct?: number;
  engine_temp_c?: number;
  coolant_temp_c?: number;
  oil_pressure_psi?: number;
  oil_temp_c?: number;
  oil_level_pct?: number;
}

export interface BackendCoolingTelemetry {
  coolant_level_pct?: number;
}

export interface BackendElectricalTelemetry {
  battery_voltage?: number;
  alternator_voltage?: number;
}

export interface BackendTransmissionTelemetry {
  transmission_temp_c?: number;
}

export interface BackendBrakeTelemetry {
  brake_temp_front_c?: number;
  brake_temp_rear_c?: number;
  brake_pad_wear_front_pct?: number;
  brake_pad_wear_rear_pct?: number;
}

export interface BackendTyreTelemetry {
  front_left_psi?: number;
  front_right_psi?: number;
  rear_left_psi?: number;
  rear_right_psi?: number;
}

export interface BackendVibrationTelemetry {
  x?: number;
  y?: number;
  z?: number;
}

export interface BackendIntakeTelemetry {
  intake_air_temp_c?: number;
  intake_manifold_pressure_kpa?: number;
}

export interface BackendTelemetry {
  schema_version?: string;
  event_type?: string;
  asset_id: string;
  asset_type?: string;
  device_id?: string;
  timestamp: string;
  make_model?: string;
  odometer_km?: number;
  engine?: BackendEngineTelemetry;
  cooling?: BackendCoolingTelemetry;
  electrical?: BackendElectricalTelemetry;
  transmission?: BackendTransmissionTelemetry;
  brakes?: BackendBrakeTelemetry;
  tyres?: BackendTyreTelemetry;
  vibration?: BackendVibrationTelemetry;
  intake?: BackendIntakeTelemetry;
  diagnostic_trouble_codes?: string[];
}

export interface BackendVehicle {
  asset_id: string;
  timestamp: string;
  health_score: number | null;
  status: BackendHealthStatus;
  active_issues: Record<string, BackendIssue>;
  telemetry: BackendTelemetry;
}

export interface BackendFleetResponse {
  count: number;
  vehicles: BackendVehicle[];
}

export interface BackendVehicleHistoryResponse {
  asset_id: string;
  count: number;
  records: BackendVehicle[];
}

export interface BackendAlert {
  id: number;
  asset_id: string;
  timestamp: string;
  issue_id: string;
  event_type: BackendAlertEventType;
  severity: BackendSeverity;
  message: string;
}

export interface BackendAlertsResponse {
  count: number;
  alerts: BackendAlert[];
}

export interface BackendHealthResponse {
  api_status: string;
  database_status: string;
  vehicle_count: number;
}
