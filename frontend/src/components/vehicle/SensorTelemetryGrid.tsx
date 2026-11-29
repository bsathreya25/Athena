import {
  BatteryCharging,
  Droplets,
  Flame,
  Gauge,
  Thermometer,
  Zap,
  Cog,
  Disc,
} from 'lucide-react';
import type { SensorMetricKey, SensorSnapshot } from '../../types/athena';

export interface SensorMeta {
  key: SensorMetricKey;
  label: string;
  unit: string;
  nominalBand: string;
  format: (value: number) => string;
  warningThreshold?: { direction: 'above' | 'below'; value: number };
  criticalThreshold?: { direction: 'above' | 'below'; value: number };
  chartColor: string;
  iconBg: string;
  iconColor: string;
  icon: typeof Thermometer;
}

export const SENSOR_METADATA: SensorMeta[] = [
  {
    key: 'engineTempC',
    label: 'Engine Temperature',
    unit: '°C',
    nominalBand: '82–96 °C',
    format: (v) => v.toFixed(1),
    warningThreshold: { direction: 'above', value: 97 },
    criticalThreshold: { direction: 'above', value: 105 },
    chartColor: '#DC2626',
    iconBg: 'bg-[#FEF2F2]',
    iconColor: 'text-[#DC2626]',
    icon: Thermometer,
  },
  {
    key: 'oilPressureKpa',
    label: 'Oil Pressure',
    unit: 'kPa',
    nominalBand: '300–420 kPa',
    format: (v) => String(Math.round(v)),
    warningThreshold: { direction: 'below', value: 280 },
    criticalThreshold: { direction: 'below', value: 210 },
    chartColor: '#3361FF',
    iconBg: 'bg-[#EEF4FF]',
    iconColor: 'text-[#3361FF]',
    icon: Gauge,
  },
  {
    key: 'batteryVoltageV',
    label: 'Battery Voltage',
    unit: 'V',
    nominalBand: '24.0–25.4 V',
    format: (v) => v.toFixed(2),
    warningThreshold: { direction: 'below', value: 23.6 },
    criticalThreshold: { direction: 'below', value: 22.8 },
    chartColor: '#10B981',
    iconBg: 'bg-[#ECFDF5]',
    iconColor: 'text-[#059669]',
    icon: BatteryCharging,
  },
  {
    key: 'coolantLevelPct',
    label: 'Coolant Level',
    unit: '%',
    nominalBand: '80–100%',
    format: (v) => String(Math.round(v)),
    warningThreshold: { direction: 'below', value: 72 },
    criticalThreshold: { direction: 'below', value: 60 },
    chartColor: '#0EA5E9',
    iconBg: 'bg-[#F0F9FF]',
    iconColor: 'text-[#0284C7]',
    icon: Droplets,
  },
  {
    key: 'engineRpm',
    label: 'Engine RPM',
    unit: 'rpm',
    nominalBand: '1,100–1,750',
    format: (v) => Math.round(v).toLocaleString('en-US'),
    warningThreshold: { direction: 'above', value: 1800 },
    criticalThreshold: { direction: 'above', value: 2100 },
    chartColor: '#3361FF',
    iconBg: 'bg-[#EEF4FF]',
    iconColor: 'text-[#3361FF]',
    icon: Zap,
  },
  {
    key: 'engineLoadPct',
    label: 'Engine Load',
    unit: '%',
    nominalBand: '35–75%',
    format: (v) => String(Math.round(v)),
    warningThreshold: { direction: 'above', value: 80 },
    criticalThreshold: { direction: 'above', value: 92 },
    chartColor: '#10B981',
    iconBg: 'bg-[#ECFDF5]',
    iconColor: 'text-[#059669]',
    icon: Cog,
  },
  {
    key: 'transmissionTempC',
    label: 'Transmission Temp',
    unit: '°C',
    nominalBand: '75–98 °C',
    format: (v) => v.toFixed(1),
    warningThreshold: { direction: 'above', value: 102 },
    criticalThreshold: { direction: 'above', value: 112 },
    chartColor: '#D97706',
    iconBg: 'bg-[#FFFBEB]',
    iconColor: 'text-[#D97706]',
    icon: Flame,
  },
  {
    key: 'brakeTempC',
    label: 'Brake Temperature',
    unit: '°C',
    nominalBand: '90–210 °C',
    format: (v) => v.toFixed(1),
    warningThreshold: { direction: 'above', value: 230 },
    criticalThreshold: { direction: 'above', value: 280 },
    chartColor: '#6366F1',
    iconBg: 'bg-[#F3F0FF]',
    iconColor: 'text-[#6366F1]',
    icon: Disc,
  },
];

export function evaluateSensorDisplayState(
  meta: SensorMeta,
  value: number
): 'nominal' | 'warning' | 'critical' {
  if (meta.criticalThreshold) {
    const breached =
      meta.criticalThreshold.direction === 'above'
        ? value >= meta.criticalThreshold.value
        : value <= meta.criticalThreshold.value;
    if (breached) return 'critical';
  }
  if (meta.warningThreshold) {
    const breached =
      meta.warningThreshold.direction === 'above'
        ? value >= meta.warningThreshold.value
        : value <= meta.warningThreshold.value;
    if (breached) return 'warning';
  }
  return 'nominal';
}

interface SensorTelemetryGridProps {
  sensors: SensorSnapshot;
  selectedMetric: SensorMetricKey;
  onSelectMetric: (metric: SensorMetricKey) => void;
}

export function SensorTelemetryGrid({
  sensors,
  selectedMetric,
  onSelectMetric,
}: SensorTelemetryGridProps) {
  return (
    <section aria-label="Vehicle sensor telemetry matrix">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {SENSOR_METADATA.map((meta, idx) => {
          const Icon = meta.icon;
          const value = sensors[meta.key];
          const state = evaluateSensorDisplayState(meta, value);
          const isSelected = selectedMetric === meta.key;

          const stateLabel =
            state === 'critical'
              ? 'Critical'
              : state === 'warning'
              ? 'Warning'
              : 'Nominal';

          const valueColor = isSelected
            ? state === 'critical'
              ? 'text-[#F87171]'
              : state === 'warning'
              ? 'text-[#FBBF24]'
              : 'text-white'
            : state === 'critical'
            ? 'text-[#DC2626]'
            : state === 'warning'
            ? 'text-[#D97706]'
            : 'text-[#0D1014]';

          const stateColor = isSelected
            ? state === 'critical'
              ? 'text-[#F87171]'
              : state === 'warning'
              ? 'text-[#FBBF24]'
              : 'text-[#34D399]'
            : state === 'critical'
            ? 'text-[#DC2626]'
            : state === 'warning'
            ? 'text-[#D97706]'
            : 'text-[#059669]';

          return (
            <button
              key={meta.key}
              type="button"
              onClick={() => onSelectMetric(meta.key)}
              className={`p-5 text-left transition-all duration-150 cursor-pointer flex flex-col justify-between min-h-[138px] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3361FF] ${
                isSelected
                  ? 'bento-obsidian text-white'
                  : 'bento-card hover:border-[#CBD5E1] text-[#0D1014]'
              }`}
            >
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <div
                    className={`font-mono text-[11px] ${
                      isSelected ? 'text-[#64748B]' : 'text-[#94A3B8]'
                    }`}
                  >
                    {String(idx + 1).padStart(2, '0')} · {stateLabel}
                  </div>
                  <div
                    className={`text-sm font-semibold mt-0.5 truncate ${
                      isSelected ? 'text-white' : 'text-[#0D1014]'
                    }`}
                  >
                    {meta.label}
                  </div>
                </div>
                <span
                  className={`w-9 h-9 rounded-xl flex items-center justify-center shrink-0 ${
                    isSelected ? 'bg-[#1A212C]' : meta.iconBg
                  }`}
                >
                  <Icon
                    className={`w-4 h-4 ${isSelected ? 'text-[#60A5FA]' : meta.iconColor}`}
                    aria-hidden="true"
                  />
                </span>
              </div>

              <div className="mt-4">
                <div className="flex items-baseline gap-1.5 font-mono tabular-nums">
                  <span className={`text-[26px] leading-none font-bold tracking-tight ${valueColor}`}>
                    {meta.format(value)}
                  </span>
                  <span
                    className={`text-xs ${
                      isSelected ? 'text-[#8B9BB4]' : 'text-[#64748B]'
                    }`}
                  >
                    {meta.unit}
                  </span>
                </div>
                <div className="mt-1.5 flex items-center justify-between gap-2 text-[11px] font-mono">
                  <span className={isSelected ? 'text-[#8B9BB4]' : 'text-[#64748B]'}>
                    Band {meta.nominalBand}
                  </span>
                  <span className={`font-medium ${stateColor}`}>
                    {isSelected ? 'Viewing' : stateLabel}
                  </span>
                </div>
              </div>
            </button>
          );
        })}
      </div>
    </section>
  );
}
