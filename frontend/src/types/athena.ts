export type HealthStatus = 'healthy' | 'warning' | 'critical';

export type Severity = 'critical' | 'warning' | 'info';

export type AlertLifecycleStatus = 'new' | 'acknowledged' | 'resolved';

export type NavigationTab = 'overview' | 'explorer' | 'alerts';

export type SensorMetricKey =
  | 'engineTempC'
  | 'oilPressureKpa'
  | 'batteryVoltageV'
  | 'coolantLevelPct'
  | 'engineRpm'
  | 'engineLoadPct'
  | 'transmissionTempC'
  | 'brakeTempC';

export type TimeframeOption = '1H' | '6H' | '24H';

export interface SensorSnapshot {
  engineTempC: number;
  oilPressureKpa: number;
  batteryVoltageV: number;
  coolantLevelPct: number;
  engineRpm: number;
  engineLoadPct: number;
  transmissionTempC: number;
  brakeTempC: number;
}

export interface SensorSeriesPoint {
  timestamp: string;
  label: string;
  engineTempC: number;
  oilPressureKpa: number;
  batteryVoltageV: number;
  coolantLevelPct: number;
  engineRpm: number;
  engineLoadPct: number;
  transmissionTempC: number;
  brakeTempC: number;
}

export interface DiagnosticTroubleCode {
  code: string;
  subsystem: string;
  description: string;
  severity: Severity;
  status: 'active' | 'pending';
  occurrences: number;
  firstSeenUtc: string;
  freezeFrameSummary: string;
}

export interface ActiveFault {
  faultId: string;
  vehicleId: string;
  subsystem: string;
  dtcCode: string;
  severity: Severity;
  summary: string;
  detectedUtc: string;
  status: 'open' | 'acknowledged';
}

export interface VehicleRecord {
  vehicleId: string;
  unitName: string;
  vin: string;
  vehicleClass: string;
  model: string;
  region: string;
  assignedRoute: string;
  odometerKm: number;
  operatingState: 'In Transit' | 'Idle' | 'Service Bay';
  healthScore: number;
  healthStatus: HealthStatus;
  activeFaultCount: number;
  lastTelemetryUtc: string;
  latestSensors: SensorSnapshot;
  dtcs: DiagnosticTroubleCode[];
  activeFaults: ActiveFault[];
  historyByTimeframe: Record<TimeframeOption, SensorSeriesPoint[]>;
}

export interface HealthDistributionBucket {
  bucket: string;
  range: string;
  status: HealthStatus;
  count: number;
  percentage: number;
}

export interface FleetOverviewPayload {
  isSampleData: boolean;
  dataSourceLabel: string;
  snapshotUtc: string;
  summary: {
    fleetHealthScore: number;
    totalVehicles: number;
    healthyCount: number;
    warningCount: number;
    criticalCount: number;
    activeFaultCount: number;
    inTransitCount: number;
    serviceBayCount: number;
  };
  healthDistribution: HealthDistributionBucket[];
  vehicles: VehicleRecord[];
  activeFaultRegister: ActiveFault[];
}

export interface AlertLifecycleStep {
  stage: 'Triggered' | 'Acknowledged' | 'Diagnostic Review' | 'Resolved';
  timestampUtc: string;
  actor: string;
  note: string;
}

export interface AlertEvent {
  alertId: string;
  vehicleId: string;
  unitName: string;
  severity: Severity;
  lifecycleStatus: AlertLifecycleStatus;
  subsystem: string;
  dtcCode: string;
  title: string;
  description: string;
  triggeredUtc: string;
  updatedUtc: string;
  resolvedUtc: string | null;
  durationMinutes: number;
  triggerSensorReading: string;
  lifecycleSteps: AlertLifecycleStep[];
}

export interface AlertVolumeBucket {
  period: string;
  newAlerts: number;
  resolvedAlerts: number;
  criticalCount: number;
}

export interface AlertCenterPayload {
  isSampleData: boolean;
  dataSourceLabel: string;
  snapshotUtc: string;
  counts: {
    newCount: number;
    acknowledgedCount: number;
    resolvedCount: number;
    criticalOpenCount: number;
    medianResolutionMinutes: number;
  };
  volumeTimeline: AlertVolumeBucket[];
  alerts: AlertEvent[];
}
