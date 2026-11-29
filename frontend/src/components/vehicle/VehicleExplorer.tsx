import { useMemo, useState } from 'react';
import { Activity, ArrowUpRight, ChevronDown, Gauge, MapPin } from 'lucide-react';
import type {
  SensorMetricKey,
  TimeframeOption,
  VehicleRecord,
} from '../../types/athena';
import { Panel } from '../common/Panel';
import {
  formatUtcShortDateTime,
  formatUtcTime,
  healthBarColor,
  healthScoreTextColor,
  HealthStatusLabel,
  SeverityLabel,
} from '../common/StatusIndicator';
import { EmptyState } from '../common/StateViews';
import { SensorTelemetryGrid } from './SensorTelemetryGrid';
import {
  HistoricalSensorCharts,
  type ChartViewMode,
} from './HistoricalSensorCharts';

interface VehicleExplorerProps {
  vehicles: VehicleRecord[];
  selectedVehicleId: string;
  onSelectVehicle: (vehicleId: string) => void;
  onOpenAlertsForVehicle: (vehicleId: string) => void;
}

export function VehicleExplorer({
  vehicles,
  selectedVehicleId,
  onSelectVehicle,
  onOpenAlertsForVehicle,
}: VehicleExplorerProps) {
  const [selectedMetric, setSelectedMetric] = useState<SensorMetricKey>('engineTempC');
  const [chartMode, setChartMode] = useState<ChartViewMode>('thermal');
  const [timeframe, setTimeframe] = useState<TimeframeOption>('6H');

  const vehicle = useMemo(() => {
    return (
      vehicles.find((v) => v.vehicleId === selectedVehicleId) ?? vehicles[0]
    );
  }, [vehicles, selectedVehicleId]);

  const priorityVehicles = useMemo(
    () =>
      vehicles
        .filter((v) => v.healthStatus !== 'healthy')
        .sort((a, b) => a.healthScore - b.healthScore),
    [vehicles]
  );

  if (!vehicle) {
    return (
      <Panel title="Vehicle Explorer">
        <EmptyState
          title="No vehicles available"
          description="Connect Athena's Python REST API or load sample fleet records to inspect vehicle telemetry."
        />
      </Panel>
    );
  }

  const handleSensorSelect = (metric: SensorMetricKey) => {
    setSelectedMetric(metric);
    setChartMode('single');
  };

  return (
    <div className="space-y-5">
      {/* Top Horizontal Floating Control Strip (inspired directly by Screenshot 2) */}
      <section
        aria-label="Vehicle selection and timeframe controls"
        className="bento-card px-4 py-3 flex flex-wrap items-center justify-between gap-3"
      >
        <div className="flex flex-wrap items-center gap-2.5">
          <div className="relative">
            <label htmlFor="vehicle-selector" className="sr-only">
              Select Vehicle
            </label>
            <select
              id="vehicle-selector"
              value={vehicle.vehicleId}
              onChange={(e) => onSelectVehicle(e.target.value)}
              className="appearance-none bg-[#F4F6FA] border border-[#E8ECF2] hover:border-[#CBD5E1] focus:border-[#3361FF] focus:bg-white focus:outline-none rounded-full pl-4 pr-9 py-2 text-xs font-mono font-semibold text-[#0D1014] cursor-pointer min-w-[240px]"
            >
              {vehicles.map((v) => (
                <option key={v.vehicleId} value={v.vehicleId}>
                  {v.vehicleId} — {v.unitName} ({v.healthScore})
                </option>
              ))}
            </select>
            <ChevronDown
              className="w-3.5 h-3.5 text-[#64748B] absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none"
              aria-hidden="true"
            />
          </div>

          {priorityVehicles.length > 0 && (
            <div className="flex flex-wrap items-center gap-1.5">
              <span className="text-xs text-[#64748B] px-1 hidden md:inline">
                Watchlist:
              </span>
              {priorityVehicles.map((pv) => {
                const isCurrent = pv.vehicleId === vehicle.vehicleId;
                return (
                  <button
                    key={pv.vehicleId}
                    type="button"
                    onClick={() => onSelectVehicle(pv.vehicleId)}
                    className={`px-3 py-1.5 rounded-full font-mono text-xs tabular-nums transition-all whitespace-nowrap cursor-pointer ${
                      isCurrent
                        ? 'bg-[#0D1014] text-white'
                        : 'bg-[#F4F6FA] border border-[#E8ECF2] text-[#475569] hover:text-[#0D1014] hover:border-[#CBD5E1]'
                    }`}
                  >
                    <span>{pv.vehicleId}</span>
                    <span className="mx-1 opacity-50">·</span>
                    <span
                      className={
                        isCurrent
                          ? healthScoreTextColor(pv.healthStatus, 'dark')
                          : healthScoreTextColor(pv.healthStatus, 'light')
                      }
                    >
                      {pv.healthScore}
                    </span>
                  </button>
                );
              })}
            </div>
          )}
        </div>

        <div className="flex items-center gap-2.5 shrink-0">
          <div
            className="inline-flex items-center p-1 bg-[#F4F6FA] border border-[#E8ECF2] rounded-full"
            role="group"
            aria-label="Historical telemetry window"
          >
            {(['1H', '6H', '24H'] as TimeframeOption[]).map((tf) => (
              <button
                key={tf}
                type="button"
                onClick={() => setTimeframe(tf)}
                className={`px-3 py-1 font-mono text-xs font-medium rounded-full transition-all whitespace-nowrap cursor-pointer ${
                  timeframe === tf
                    ? 'bg-white text-[#0D1014] shadow-xs'
                    : 'text-[#64748B] hover:text-[#0D1014]'
                }`}
              >
                {tf}
              </button>
            ))}
          </div>

          <button
            type="button"
            onClick={() => onOpenAlertsForVehicle(vehicle.vehicleId)}
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-medium text-white bg-[#0D1014] hover:bg-[#1E242E] rounded-full transition-colors whitespace-nowrap cursor-pointer"
          >
            <span>Unit Alerts</span>
            <ArrowUpRight className="w-3.5 h-3.5" aria-hidden="true" />
          </button>
        </div>
      </section>

      {/* Hero Bento Row: Signature Obsidian Health Score Card + White Asset Identity Card */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-stretch">
        <div className="lg:col-span-4 bento-obsidian p-6 flex flex-col justify-between">
          <div className="flex items-start justify-between gap-3">
            <div>
              <span className="text-xs font-medium text-[#94A3B8]">
                Vehicle Health Score
              </span>
              <div className="mt-1">
                <HealthStatusLabel status={vehicle.healthStatus} surface="dark" />
              </div>
            </div>
            <span className="w-10 h-10 rounded-xl bg-[#171E28] flex items-center justify-center shrink-0">
              <Activity className="w-4 h-4 text-[#34D399]" aria-hidden="true" />
            </span>
          </div>

          <div className="mt-5">
            <div className="flex items-baseline gap-2 font-mono tabular-nums">
              <span
                className={`text-4xl font-bold tracking-tight ${healthScoreTextColor(
                  vehicle.healthStatus,
                  'dark'
                )}`}
              >
                {vehicle.healthScore}
              </span>
              <span className="text-sm text-[#64748B]">/ 100</span>
            </div>
            <div className="mt-3 h-2 w-full bg-[#1C222C] rounded-full overflow-hidden">
              <div
                className={`h-full rounded-full ${healthBarColor(vehicle.healthStatus)}`}
                style={{ width: `${vehicle.healthScore}%` }}
              />
            </div>
            <p className="mt-2.5 text-xs font-mono text-[#8B9BB4]">
              {vehicle.activeFaultCount} active{' '}
              {vehicle.activeFaultCount === 1 ? 'fault' : 'faults'} ·{' '}
              {vehicle.dtcs.length} DTCs latched
            </p>
          </div>
        </div>

        <div className="lg:col-span-8 bento-card p-6 flex flex-col justify-between">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div>
              <div className="font-mono text-xs text-[#64748B]">
                {vehicle.vehicleId} · {vehicle.operatingState}
              </div>
              <h2 className="text-xl font-bold text-[#0D1014] tracking-tight mt-1">
                {vehicle.unitName}
              </h2>
              <p className="text-xs text-[#64748B] mt-1">
                {vehicle.model} · {vehicle.vehicleClass} · VIN{' '}
                <span className="font-mono text-[#0D1014]">{vehicle.vin}</span>
              </p>
            </div>
            <span className="w-10 h-10 rounded-xl bg-[#EEF4FF] flex items-center justify-center shrink-0">
              <Gauge className="w-4 h-4 text-[#3361FF]" aria-hidden="true" />
            </span>
          </div>

          <div className="mt-5 pt-4 border-t border-[#EEF2F6] grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
            <div>
              <span className="text-[#64748B] flex items-center gap-1.5">
                <MapPin className="w-3.5 h-3.5 text-[#94A3B8]" aria-hidden="true" />
                <span>Assigned Corridor</span>
              </span>
              <div className="text-[#0D1014] font-semibold mt-1">
                {vehicle.region} · {vehicle.assignedRoute}
              </div>
            </div>
            <div>
              <span className="text-[#64748B]">Odometer</span>
              <div className="font-mono tabular-nums text-[#0D1014] font-semibold mt-1">
                {vehicle.odometerKm.toLocaleString('en-US')} km
              </div>
            </div>
            <div>
              <span className="text-[#64748B]">Last Telemetry Frame</span>
              <div className="font-mono tabular-nums text-[#0D1014] font-semibold mt-1">
                {formatUtcTime(vehicle.lastTelemetryUtc)}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 8-Sensor Telemetry Readout Matrix */}
      <SensorTelemetryGrid
        sensors={vehicle.latestSensors}
        selectedMetric={selectedMetric}
        onSelectMetric={handleSensorSelect}
      />

      {/* Historical Sensor Charts */}
      <HistoricalSensorCharts
        vehicleId={vehicle.vehicleId}
        historyByTimeframe={vehicle.historyByTimeframe}
        timeframe={timeframe}
        chartMode={chartMode}
        onChangeChartMode={setChartMode}
        selectedMetric={selectedMetric}
      />

      {/* Bottom Diagnostics Split: DTCs + Active Faults */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5 items-stretch">
        <div className="xl:col-span-6 min-w-0">
          <Panel
            title="Diagnostic Trouble Codes (DTC)"
            subtitle={`${vehicle.dtcs.length} latched or pending codes on J1939 / OBD-II bus`}
            noPadding
            className="h-full"
          >
            {vehicle.dtcs.length === 0 ? (
              <EmptyState
                title="No active diagnostic trouble codes"
                description={`${vehicle.vehicleId} has zero active or pending DTCs in the current telemetry snapshot.`}
              />
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="border-b border-[#EEF2F6] bg-[#F8FAFC] text-xs font-medium text-[#64748B]">
                      <th className="py-3 pl-6 pr-3 whitespace-nowrap">Code</th>
                      <th className="py-3 px-3 whitespace-nowrap">Severity</th>
                      <th className="py-3 px-3">Description &amp; Freeze Frame</th>
                      <th className="py-3 pl-3 pr-6 text-right whitespace-nowrap">
                        Count
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#EEF2F6] text-xs">
                    {vehicle.dtcs.map((dtc) => (
                      <tr
                        key={`${dtc.code}-${dtc.firstSeenUtc}`}
                        className="hover:bg-[#F8FAFC] transition-colors"
                      >
                        <td className="py-3.5 pl-6 pr-3 align-top whitespace-nowrap">
                          <div className="font-mono font-semibold text-[#0D1014]">
                            {dtc.code}
                          </div>
                          <div className="text-[11px] text-[#64748B] mt-0.5">
                            {dtc.subsystem}
                          </div>
                        </td>
                        <td className="py-3.5 px-3 align-top whitespace-nowrap">
                          <SeverityLabel severity={dtc.severity} />
                          <div className="text-[11px] text-[#94A3B8] mt-0.5 capitalize">
                            {dtc.status}
                          </div>
                        </td>
                        <td className="py-3.5 px-3 align-top">
                          <div className="text-[#0D1014] font-medium">
                            {dtc.description}
                          </div>
                          <div className="text-[11px] font-mono tabular-nums text-[#64748B] mt-1">
                            {dtc.freezeFrameSummary}
                          </div>
                          <div className="text-[11px] text-[#94A3B8] mt-0.5">
                            First seen {formatUtcShortDateTime(dtc.firstSeenUtc)}
                          </div>
                        </td>
                        <td className="py-3.5 pl-3 pr-6 align-top text-right font-mono tabular-nums text-[#0D1014] font-medium whitespace-nowrap">
                          {dtc.occurrences}×
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </Panel>
        </div>

        <div className="xl:col-span-6 min-w-0">
          <Panel
            title="Active Faults"
            subtitle={`Open fault events linked to ${vehicle.vehicleId}`}
            noPadding
            className="h-full"
            action={
              <button
                type="button"
                onClick={() => onOpenAlertsForVehicle(vehicle.vehicleId)}
                className="inline-flex items-center gap-1 px-3.5 py-1.5 text-xs font-medium text-[#3361FF] hover:text-[#2550E6] bg-[#EEF4FF] rounded-full transition-colors whitespace-nowrap cursor-pointer"
              >
                <span>Open in Alert Center</span>
                <ArrowUpRight className="w-3.5 h-3.5" aria-hidden="true" />
              </button>
            }
          >
            {vehicle.activeFaults.length === 0 ? (
              <EmptyState
                title="No active faults recorded"
                description={`All monitored subsystems on ${vehicle.vehicleId} are operating within configured thresholds.`}
              />
            ) : (
              <div className="divide-y divide-[#EEF2F6]">
                {vehicle.activeFaults.map((fault) => (
                  <div
                    key={fault.faultId}
                    className="px-6 py-4 hover:bg-[#F8FAFC] transition-colors space-y-1.5"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-2 text-xs">
                        <span className="font-mono font-semibold text-[#0D1014]">
                          {fault.faultId}
                        </span>
                        <span className="text-[#CBD5E1]" aria-hidden="true">
                          ·
                        </span>
                        <span className="font-mono font-medium text-[#3361FF]">
                          {fault.dtcCode}
                        </span>
                        <span className="text-[#CBD5E1]" aria-hidden="true">
                          ·
                        </span>
                        <span className="text-[#64748B]">{fault.subsystem}</span>
                      </div>
                      <SeverityLabel severity={fault.severity} />
                    </div>
                    <p className="text-xs text-[#0D1014] leading-relaxed">
                      {fault.summary}
                    </p>
                    <div className="flex items-center justify-between text-[11px] text-[#64748B] pt-0.5">
                      <span className="font-mono tabular-nums">
                        Detected {formatUtcShortDateTime(fault.detectedUtc)}
                      </span>
                      <span className="capitalize">
                        State:{' '}
                        <span className="font-medium text-[#0D1014]">
                          {fault.status}
                        </span>
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </Panel>
        </div>
      </div>
    </div>
  );
}
