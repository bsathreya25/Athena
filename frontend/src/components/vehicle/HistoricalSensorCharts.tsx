import {
  Area,
  AreaChart,
  CartesianGrid,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type {
  SensorMetricKey,
  SensorSeriesPoint,
  TimeframeOption,
} from '../../types/athena';
import { Panel } from '../common/Panel';
import { SENSOR_METADATA } from './SensorTelemetryGrid';

export type ChartViewMode = 'single' | 'thermal' | 'powertrain' | 'fluids';

interface HistoricalSensorChartsProps {
  vehicleId: string;
  historyByTimeframe: Record<TimeframeOption, SensorSeriesPoint[]>;
  timeframe: TimeframeOption;
  chartMode: ChartViewMode;
  onChangeChartMode: (mode: ChartViewMode) => void;
  selectedMetric: SensorMetricKey;
}

interface CustomTooltipPayloadItem {
  name: string;
  value: number;
  color: string;
  dataKey: string;
}

function TelemetryTooltip({
  active,
  payload,
  label,
}: {
  active?: boolean;
  payload?: CustomTooltipPayloadItem[];
  label?: string;
}) {
  if (!active || !payload?.length) return null;

  return (
    <div className="bg-[#0E1116] border border-[#252D3A] rounded-xl px-3.5 py-2.5 text-xs shadow-xl min-w-[190px]">
      <div className="font-mono tabular-nums text-[#8B9BB4] pb-1.5 mb-1.5 border-b border-[#1E242E]">
        {label} UTC
      </div>
      <div className="space-y-1.5">
        {payload.map((entry) => {
          const meta = SENSOR_METADATA.find((m) => m.key === entry.dataKey);
          return (
            <div
              key={entry.dataKey}
              className="flex items-center justify-between gap-4 font-mono tabular-nums"
            >
              <span className="flex items-center gap-2 text-[#94A3B8]">
                <span
                  className="w-2 h-2 rounded-full shrink-0"
                  style={{ backgroundColor: entry.color }}
                />
                <span className="font-sans">{meta?.label ?? entry.name}</span>
              </span>
              <span className="text-white font-semibold">
                {meta ? `${meta.format(entry.value)} ${meta.unit}` : entry.value}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export function HistoricalSensorCharts({
  vehicleId,
  historyByTimeframe,
  timeframe,
  chartMode,
  onChangeChartMode,
  selectedMetric,
}: HistoricalSensorChartsProps) {
  const data = historyByTimeframe[timeframe];
  const activeMeta =
    SENSOR_METADATA.find((m) => m.key === selectedMetric) ?? SENSOR_METADATA[0];

  const modeTabs: { id: ChartViewMode; label: string }[] = [
    { id: 'thermal', label: 'Thermal' },
    { id: 'powertrain', label: 'Powertrain' },
    { id: 'fluids', label: 'Fluids & Bus' },
    { id: 'single', label: activeMeta.label },
  ];

  const renderChart = () => {
    if (chartMode === 'single') {
      return (
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 14, right: 18, left: 0, bottom: 4 }}>
            <defs>
              <linearGradient id="athenaLightAreaGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#3361FF" stopOpacity={0.16} />
                <stop offset="95%" stopColor="#3361FF" stopOpacity={0.01} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 5" vertical={false} stroke="#E2E8F0" />
            <XAxis
              dataKey="label"
              tick={{ fill: '#64748B', fontSize: 12, fontFamily: 'IBM Plex Mono, monospace' }}
              axisLine={false}
              tickLine={false}
              dy={6}
            />
            <YAxis
              domain={['auto', 'auto']}
              tick={{ fill: '#64748B', fontSize: 12, fontFamily: 'IBM Plex Mono, monospace' }}
              axisLine={false}
              tickLine={false}
              width={52}
            />
            <Tooltip content={<TelemetryTooltip />} />
            {activeMeta.warningThreshold && (
              <ReferenceLine
                y={activeMeta.warningThreshold.value}
                stroke="#D97706"
                strokeDasharray="4 4"
                strokeWidth={1.5}
                label={{
                  value: `Warning ${activeMeta.warningThreshold.value} ${activeMeta.unit}`,
                  position: 'insideTopRight',
                  fill: '#D97706',
                  fontSize: 11,
                  fontFamily: 'IBM Plex Mono, monospace',
                }}
              />
            )}
            {activeMeta.criticalThreshold && (
              <ReferenceLine
                y={activeMeta.criticalThreshold.value}
                stroke="#DC2626"
                strokeDasharray="4 4"
                strokeWidth={1.5}
                label={{
                  value: `Critical ${activeMeta.criticalThreshold.value} ${activeMeta.unit}`,
                  position: 'insideBottomRight',
                  fill: '#DC2626',
                  fontSize: 11,
                  fontFamily: 'IBM Plex Mono, monospace',
                }}
              />
            )}
            <Area
              type="monotone"
              dataKey={activeMeta.key}
              name={activeMeta.label}
              stroke="#3361FF"
              strokeWidth={2.5}
              fill="url(#athenaLightAreaGrad)"
              dot={{ r: 4.5, fill: '#FFFFFF', stroke: '#3361FF', strokeWidth: 2.5 }}
              activeDot={{ r: 6, fill: '#3361FF', stroke: '#FFFFFF', strokeWidth: 2 }}
              isAnimationActive={false}
            />
          </AreaChart>
        </ResponsiveContainer>
      );
    }

    if (chartMode === 'thermal') {
      return (
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 14, right: 18, left: 0, bottom: 4 }}>
            <CartesianGrid strokeDasharray="3 5" vertical={false} stroke="#E2E8F0" />
            <XAxis
              dataKey="label"
              tick={{ fill: '#64748B', fontSize: 12, fontFamily: 'IBM Plex Mono, monospace' }}
              axisLine={false}
              tickLine={false}
              dy={6}
            />
            <YAxis
              domain={['auto', 'auto']}
              tick={{ fill: '#64748B', fontSize: 12, fontFamily: 'IBM Plex Mono, monospace' }}
              axisLine={false}
              tickLine={false}
              width={48}
              unit="°"
            />
            <Tooltip content={<TelemetryTooltip />} />
            <Line
              type="monotone"
              dataKey="brakeTempC"
              name="Brake Temperature"
              stroke="#64748B"
              strokeWidth={2.25}
              dot={{ r: 4.5, fill: '#FFFFFF', stroke: '#64748B', strokeWidth: 2.25 }}
              activeDot={{ r: 6 }}
              isAnimationActive={false}
            />
            <Line
              type="monotone"
              dataKey="transmissionTempC"
              name="Transmission Temp"
              stroke="#10B981"
              strokeWidth={2.25}
              dot={{ r: 4.5, fill: '#FFFFFF', stroke: '#10B981', strokeWidth: 2.25 }}
              activeDot={{ r: 6 }}
              isAnimationActive={false}
            />
            <Line
              type="monotone"
              dataKey="engineTempC"
              name="Engine Temperature"
              stroke="#3361FF"
              strokeWidth={2.5}
              dot={{ r: 4.5, fill: '#FFFFFF', stroke: '#3361FF', strokeWidth: 2.5 }}
              activeDot={{ r: 6 }}
              isAnimationActive={false}
            />
          </LineChart>
        </ResponsiveContainer>
      );
    }

    if (chartMode === 'powertrain') {
      return (
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 14, right: 18, left: 0, bottom: 4 }}>
            <CartesianGrid strokeDasharray="3 5" vertical={false} stroke="#E2E8F0" />
            <XAxis
              dataKey="label"
              tick={{ fill: '#64748B', fontSize: 12, fontFamily: 'IBM Plex Mono, monospace' }}
              axisLine={false}
              tickLine={false}
              dy={6}
            />
            <YAxis
              yAxisId="rpm"
              domain={['auto', 'auto']}
              tick={{ fill: '#64748B', fontSize: 12, fontFamily: 'IBM Plex Mono, monospace' }}
              axisLine={false}
              tickLine={false}
              width={54}
            />
            <YAxis
              yAxisId="pct"
              orientation="right"
              domain={[0, 100]}
              tick={{ fill: '#64748B', fontSize: 12, fontFamily: 'IBM Plex Mono, monospace' }}
              axisLine={false}
              tickLine={false}
              width={42}
              unit="%"
            />
            <Tooltip content={<TelemetryTooltip />} />
            <Line
              yAxisId="rpm"
              type="monotone"
              dataKey="engineRpm"
              name="Engine RPM"
              stroke="#3361FF"
              strokeWidth={2.5}
              dot={{ r: 4.5, fill: '#FFFFFF', stroke: '#3361FF', strokeWidth: 2.5 }}
              activeDot={{ r: 6 }}
              isAnimationActive={false}
            />
            <Line
              yAxisId="pct"
              type="monotone"
              dataKey="engineLoadPct"
              name="Engine Load"
              stroke="#10B981"
              strokeWidth={2.25}
              dot={{ r: 4.5, fill: '#FFFFFF', stroke: '#10B981', strokeWidth: 2.25 }}
              activeDot={{ r: 6 }}
              isAnimationActive={false}
            />
          </LineChart>
        </ResponsiveContainer>
      );
    }

    return (
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 14, right: 18, left: 0, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 5" vertical={false} stroke="#E2E8F0" />
          <XAxis
            dataKey="label"
            tick={{ fill: '#64748B', fontSize: 12, fontFamily: 'IBM Plex Mono, monospace' }}
            axisLine={false}
            tickLine={false}
            dy={6}
          />
          <YAxis
            yAxisId="kpa"
            domain={['auto', 'auto']}
            tick={{ fill: '#64748B', fontSize: 12, fontFamily: 'IBM Plex Mono, monospace' }}
            axisLine={false}
            tickLine={false}
            width={48}
          />
          <YAxis
            yAxisId="pct"
            orientation="right"
            domain={[0, 100]}
            tick={{ fill: '#64748B', fontSize: 12, fontFamily: 'IBM Plex Mono, monospace' }}
            axisLine={false}
            tickLine={false}
            width={42}
            unit="%"
          />
          <Tooltip content={<TelemetryTooltip />} />
          <Line
            yAxisId="kpa"
            type="monotone"
            dataKey="oilPressureKpa"
            name="Oil Pressure"
            stroke="#3361FF"
            strokeWidth={2.5}
            dot={{ r: 4.5, fill: '#FFFFFF', stroke: '#3361FF', strokeWidth: 2.5 }}
            activeDot={{ r: 6 }}
            isAnimationActive={false}
          />
          <Line
            yAxisId="pct"
            type="monotone"
            dataKey="coolantLevelPct"
            name="Coolant Level"
            stroke="#0EA5E9"
            strokeWidth={2.25}
            dot={{ r: 4.5, fill: '#FFFFFF', stroke: '#0EA5E9', strokeWidth: 2.25 }}
            activeDot={{ r: 6 }}
            isAnimationActive={false}
          />
          <Line
            yAxisId="pct"
            type="monotone"
            dataKey="batteryVoltageV"
            name="Battery Voltage"
            stroke="#10B981"
            strokeWidth={2.25}
            dot={{ r: 4.5, fill: '#FFFFFF', stroke: '#10B981', strokeWidth: 2.25 }}
            activeDot={{ r: 6 }}
            isAnimationActive={false}
          />
        </LineChart>
      </ResponsiveContainer>
    );
  };

  const legendItems =
    chartMode === 'thermal'
      ? [
          { label: 'Engine Temp (°C)', color: '#3361FF' },
          { label: 'Transmission Temp (°C)', color: '#10B981' },
          { label: 'Brake Temp (°C)', color: '#64748B' },
        ]
      : chartMode === 'powertrain'
      ? [
          { label: 'Engine RPM (Left Axis)', color: '#3361FF' },
          { label: 'Engine Load % (Right Axis)', color: '#10B981' },
        ]
      : chartMode === 'fluids'
      ? [
          { label: 'Oil Pressure kPa (Left)', color: '#3361FF' },
          { label: 'Coolant Level % (Right)', color: '#0EA5E9' },
          { label: 'Battery Voltage V (Right)', color: '#10B981' },
        ]
      : [
          {
            label: `${activeMeta.label} (${activeMeta.unit}) · Nominal ${activeMeta.nominalBand}`,
            color: '#3361FF',
          },
        ];

  return (
    <Panel
      title={`Historical Sensor Telemetry · ${vehicleId}`}
      subtitle={`Window ${timeframe} UTC · Sampled sensor traces`}
      action={
        <div
          className="inline-flex items-center p-1 bg-[#F4F6FA] border border-[#E8ECF2] rounded-xl"
          role="group"
          aria-label="Chart subsystem view"
        >
          {modeTabs.map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => onChangeChartMode(tab.id)}
              className={`px-3 py-1.5 text-xs font-medium rounded-lg transition-all whitespace-nowrap cursor-pointer ${
                chartMode === tab.id
                  ? 'bg-white text-[#0D1014] shadow-xs'
                  : 'text-[#64748B] hover:text-[#0D1014]'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      }
    >
      <div className="flex flex-wrap items-center gap-x-5 gap-y-2 mb-4 text-xs text-[#475569]">
        {legendItems.map((item) => (
          <span key={item.label} className="inline-flex items-center gap-2">
            <span
              className="w-2.5 h-2.5 rounded-full inline-block shrink-0"
              style={{ backgroundColor: item.color }}
              aria-hidden="true"
            />
            <span>{item.label}</span>
          </span>
        ))}
      </div>

      <div className="h-80 w-full">{renderChart()}</div>
    </Panel>
  );
}
