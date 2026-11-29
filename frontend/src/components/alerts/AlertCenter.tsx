import { useEffect, useMemo, useState } from 'react';
import {
  Bell,
  CheckCircle2,
  ChevronDown,
  Clock,
  OctagonAlert,
  RotateCcw,
  Search,
} from 'lucide-react';
import type {
  AlertCenterPayload,
  AlertLifecycleStatus,
  Severity,
  VehicleRecord,
} from '../../types/athena';
import { Panel } from '../common/Panel';
import {
  AlertLifecycleLabel,
  formatDurationMinutes,
  formatUtcShortDateTime,
  SeverityLabel,
} from '../common/StatusIndicator';
import { EmptyState } from '../common/StateViews';
import { AlertLifecycleCharts } from './AlertLifecycleCharts';
import { AlertInspectorPanel } from './AlertInspectorPanel';

interface AlertCenterProps {
  data: AlertCenterPayload;
  vehicles: VehicleRecord[];
  initialVehicleFilter: string;
  initialSeverityFilter: 'all' | Severity;
  onClearInitialFilters: () => void;
  onInspectVehicle: (vehicleId: string) => void;
  onUpdateAlertStatus: (alertId: string, nextStatus: AlertLifecycleStatus) => void;
}

export function AlertCenter({
  data,
  vehicles,
  initialVehicleFilter,
  initialSeverityFilter,
  onClearInitialFilters,
  onInspectVehicle,
  onUpdateAlertStatus,
}: AlertCenterProps) {
  const [severityFilter, setSeverityFilter] = useState<'all' | Severity>(
    initialSeverityFilter || 'all'
  );
  const [lifecycleFilter, setLifecycleFilter] = useState<'all' | AlertLifecycleStatus>(
    'all'
  );
  const [vehicleFilter, setVehicleFilter] = useState<string>(
    initialVehicleFilter || 'all'
  );
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedAlertId, setSelectedAlertId] = useState<string>(
    data.alerts[0]?.alertId ?? ''
  );

  useEffect(() => {
    if (initialVehicleFilter) {
      setVehicleFilter(initialVehicleFilter);
    }
  }, [initialVehicleFilter]);

  useEffect(() => {
    if (initialSeverityFilter && initialSeverityFilter !== 'all') {
      setSeverityFilter(initialSeverityFilter);
    }
  }, [initialSeverityFilter]);

  const counts = useMemo(() => {
    let newCount = 0;
    let acknowledgedCount = 0;
    let resolvedCount = 0;
    let criticalOpenCount = 0;

    for (const alert of data.alerts) {
      if (alert.lifecycleStatus === 'new') newCount += 1;
      else if (alert.lifecycleStatus === 'acknowledged') acknowledgedCount += 1;
      else resolvedCount += 1;

      if (alert.severity === 'critical' && alert.lifecycleStatus !== 'resolved') {
        criticalOpenCount += 1;
      }
    }

    return {
      newCount,
      acknowledgedCount,
      resolvedCount,
      criticalOpenCount,
      medianResolutionMinutes: data.counts.medianResolutionMinutes,
    };
  }, [data]);

  const filteredAlerts = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return data.alerts.filter((alert) => {
      if (severityFilter !== 'all' && alert.severity !== severityFilter) return false;
      if (lifecycleFilter !== 'all' && alert.lifecycleStatus !== lifecycleFilter)
        return false;
      if (vehicleFilter !== 'all' && alert.vehicleId !== vehicleFilter) return false;
      if (!q) return true;
      return (
        alert.alertId.toLowerCase().includes(q) ||
        alert.vehicleId.toLowerCase().includes(q) ||
        alert.dtcCode.toLowerCase().includes(q) ||
        alert.subsystem.toLowerCase().includes(q) ||
        alert.title.toLowerCase().includes(q)
      );
    });
  }, [data.alerts, severityFilter, lifecycleFilter, vehicleFilter, searchQuery]);

  const selectedAlert = useMemo(() => {
    return (
      filteredAlerts.find((a) => a.alertId === selectedAlertId) ??
      filteredAlerts[0] ??
      null
    );
  }, [filteredAlerts, selectedAlertId]);

  const hasActiveFilters =
    severityFilter !== 'all' ||
    lifecycleFilter !== 'all' ||
    vehicleFilter !== 'all' ||
    searchQuery.trim().length > 0;

  const resetFilters = () => {
    setSeverityFilter('all');
    setLifecycleFilter('all');
    setVehicleFilter('all');
    setSearchQuery('');
    onClearInitialFilters();
  };

  return (
    <div className="space-y-5">
      {/* Top Horizontal Floating Filter Strip (matching Screenshot 2) */}
      <section
        aria-label="Alert event filters"
        className="bento-card px-4 py-3 flex flex-wrap items-center justify-between gap-3"
      >
        <div className="flex flex-wrap items-center gap-2.5">
          {/* Severity Filter */}
          <div
            className="inline-flex items-center p-1 bg-[#F4F6FA] border border-[#E8ECF2] rounded-xl"
            role="group"
            aria-label="Filter by severity"
          >
            {(
              [
                { id: 'all', label: 'All' },
                { id: 'critical', label: 'Critical' },
                { id: 'warning', label: 'Warning' },
                { id: 'info', label: 'Advisory' },
              ] as const
            ).map((opt) => (
              <button
                key={opt.id}
                type="button"
                onClick={() => setSeverityFilter(opt.id)}
                className={`px-3 py-1 text-xs font-medium rounded-lg transition-all whitespace-nowrap cursor-pointer ${
                  severityFilter === opt.id
                    ? 'bg-white text-[#0D1014] shadow-xs'
                    : 'text-[#64748B] hover:text-[#0D1014]'
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>

          {/* Lifecycle State Filter */}
          <div
            className="inline-flex items-center p-1 bg-[#F4F6FA] border border-[#E8ECF2] rounded-xl"
            role="group"
            aria-label="Filter by alert lifecycle status"
          >
            {(
              [
                { id: 'all', label: 'All States' },
                { id: 'new', label: 'New' },
                { id: 'acknowledged', label: 'Acknowledged' },
                { id: 'resolved', label: 'Resolved' },
              ] as const
            ).map((opt) => (
              <button
                key={opt.id}
                type="button"
                onClick={() => setLifecycleFilter(opt.id)}
                className={`px-3 py-1 text-xs font-medium rounded-lg transition-all whitespace-nowrap cursor-pointer ${
                  lifecycleFilter === opt.id
                    ? 'bg-white text-[#0D1014] shadow-xs'
                    : 'text-[#64748B] hover:text-[#0D1014]'
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>

          {/* Vehicle Filter */}
          <div className="relative">
            <label htmlFor="alert-vehicle-filter" className="sr-only">
              Filter alerts by vehicle
            </label>
            <select
              id="alert-vehicle-filter"
              value={vehicleFilter}
              onChange={(e) => {
                setVehicleFilter(e.target.value);
                if (e.target.value === 'all') {
                  onClearInitialFilters();
                }
              }}
              className="appearance-none bg-[#F4F6FA] border border-[#E8ECF2] hover:border-[#CBD5E1] focus:border-[#3361FF] focus:bg-white focus:outline-none rounded-full pl-3.5 pr-8 py-1.5 text-xs font-medium text-[#0D1014] cursor-pointer"
            >
              <option value="all">All Vehicles ({vehicles.length})</option>
              {vehicles.map((v) => (
                <option key={v.vehicleId} value={v.vehicleId}>
                  {v.vehicleId} — {v.unitName}
                </option>
              ))}
            </select>
            <ChevronDown
              className="w-3.5 h-3.5 text-[#64748B] absolute right-2.5 top-1/2 -translate-y-1/2 pointer-events-none"
              aria-hidden="true"
            />
          </div>
        </div>

        <div className="flex items-center gap-2">
          <div className="relative">
            <Search
              className="w-3.5 h-3.5 text-[#94A3B8] absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none"
              aria-hidden="true"
            />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search alert ID, DTC..."
              aria-label="Search alert event history"
              className="w-48 sm:w-56 pl-8 pr-3.5 py-1.5 text-xs bg-[#F4F6FA] border border-[#E8ECF2] rounded-full text-[#0D1014] placeholder-[#94A3B8] focus:outline-none focus:bg-white focus:border-[#3361FF]"
            />
          </div>

          {hasActiveFilters && (
            <button
              type="button"
              onClick={resetFilters}
              className="inline-flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-medium text-white bg-[#0D1014] hover:bg-[#1E242E] rounded-full transition-colors whitespace-nowrap cursor-pointer"
            >
              <RotateCcw className="w-3 h-3" aria-hidden="true" />
              <span>Reset</span>
            </button>
          )}
        </div>
      </section>

      {/* 4-Card Bento KPI Strip: 1 Obsidian + 3 White */}
      <section
        aria-label="Alert summary counts"
        className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4"
      >
        <div className="bento-obsidian p-6 flex flex-col justify-between min-h-[144px]">
          <div className="flex items-start justify-between gap-3">
            <span className="text-xs font-medium text-[#94A3B8]">New Alerts</span>
            <span className="w-9 h-9 rounded-xl bg-[#2D1418] flex items-center justify-center shrink-0">
              <OctagonAlert className="w-4 h-4 text-[#F87171]" aria-hidden="true" />
            </span>
          </div>
          <div className="mt-4">
            <div className="font-mono tabular-nums text-[32px] leading-none font-bold text-white">
              {counts.newCount}
            </div>
            <p className="mt-2 text-xs font-mono tabular-nums text-[#F87171]">
              {counts.criticalOpenCount} critical unresolved
            </p>
          </div>
        </div>

        <div className="bento-card p-6 flex flex-col justify-between min-h-[144px]">
          <div className="flex items-start justify-between gap-3">
            <span className="text-xs font-medium text-[#64748B]">Acknowledged</span>
            <span className="w-9 h-9 rounded-xl bg-[#FFFBEB] flex items-center justify-center shrink-0">
              <Clock className="w-4 h-4 text-[#D97706]" aria-hidden="true" />
            </span>
          </div>
          <div className="mt-4">
            <div className="font-mono tabular-nums text-[32px] leading-none font-bold text-[#0D1014]">
              {counts.acknowledgedCount}
            </div>
            <p className="mt-2 text-xs font-mono text-[#64748B]">
              Active dispatch / bay review
            </p>
          </div>
        </div>

        <div className="bento-card p-6 flex flex-col justify-between min-h-[144px]">
          <div className="flex items-start justify-between gap-3">
            <span className="text-xs font-medium text-[#64748B]">Resolved Alerts</span>
            <span className="w-9 h-9 rounded-xl bg-[#ECFDF5] flex items-center justify-center shrink-0">
              <CheckCircle2 className="w-4 h-4 text-[#059669]" aria-hidden="true" />
            </span>
          </div>
          <div className="mt-4">
            <div className="font-mono tabular-nums text-[32px] leading-none font-bold text-[#0D1014]">
              {counts.resolvedCount}
            </div>
            <p className="mt-2 text-xs font-mono tabular-nums text-[#059669]">
              Median MTTR {formatDurationMinutes(counts.medianResolutionMinutes)}
            </p>
          </div>
        </div>

        <div className="bento-card p-6 flex flex-col justify-between min-h-[144px]">
          <div className="flex items-start justify-between gap-3">
            <span className="text-xs font-medium text-[#64748B]">Total Alert Events</span>
            <span className="w-9 h-9 rounded-xl bg-[#EEF4FF] flex items-center justify-center shrink-0">
              <Bell className="w-4 h-4 text-[#3361FF]" aria-hidden="true" />
            </span>
          </div>
          <div className="mt-4">
            <div className="font-mono tabular-nums text-[32px] leading-none font-bold text-[#0D1014]">
              {data.alerts.length}
            </div>
            <p className="mt-2 text-xs font-mono tabular-nums text-[#64748B]">
              {filteredAlerts.length} matching active filters
            </p>
          </div>
        </div>
      </section>

      {/* Alert Lifecycle Visualizations */}
      <AlertLifecycleCharts
        volumeTimeline={data.volumeTimeline}
        newCount={counts.newCount}
        acknowledgedCount={counts.acknowledgedCount}
        resolvedCount={counts.resolvedCount}
        medianResolutionMinutes={counts.medianResolutionMinutes}
        activeLifecycleFilter={lifecycleFilter}
        onSelectLifecycleFilter={setLifecycleFilter}
      />

      {/* Alert Event History Table + Lifecycle Inspector Split */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5 items-start">
        <div className="xl:col-span-7 min-w-0">
          <Panel
            title="Alert Event History"
            subtitle={`${filteredAlerts.length} events · Select a row to inspect lifecycle progression`}
            noPadding
          >
            {filteredAlerts.length === 0 ? (
              <EmptyState
                title="No alerts match the current filters"
                description="Broaden your severity, vehicle, or lifecycle filter criteria to view additional alert history."
                actionLabel="Reset All Filters"
                onAction={resetFilters}
              />
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="border-b border-[#EEF2F6] bg-[#F8FAFC] text-xs font-medium text-[#64748B]">
                      <th className="py-3 pl-6 pr-3 whitespace-nowrap">Alert / Time</th>
                      <th className="py-3 px-3 whitespace-nowrap">Vehicle</th>
                      <th className="py-3 px-3 whitespace-nowrap">Severity</th>
                      <th className="py-3 px-3">Event &amp; Code</th>
                      <th className="py-3 pl-3 pr-6 text-right whitespace-nowrap">
                        Lifecycle
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#EEF2F6] text-xs">
                    {filteredAlerts.map((alert) => {
                      const isSelected = selectedAlert?.alertId === alert.alertId;
                      return (
                        <tr
                          key={alert.alertId}
                          onClick={() => setSelectedAlertId(alert.alertId)}
                          tabIndex={0}
                          onKeyDown={(e) => {
                            if (e.key === 'Enter' || e.key === ' ') {
                              e.preventDefault();
                              setSelectedAlertId(alert.alertId);
                            }
                          }}
                          className={`transition-colors duration-150 cursor-pointer focus-visible:outline-none ${
                            isSelected ? 'bg-[#EEF4FF]/70' : 'hover:bg-[#F8FAFC]'
                          }`}
                        >
                          <td className="py-3 pl-6 pr-3 whitespace-nowrap align-top">
                            <div
                              className={`font-mono font-semibold ${
                                isSelected ? 'text-[#3361FF]' : 'text-[#0D1014]'
                              }`}
                            >
                              {alert.alertId}
                            </div>
                            <div className="font-mono tabular-nums text-[11px] text-[#64748B] mt-0.5">
                              {formatUtcShortDateTime(alert.triggeredUtc)}
                            </div>
                          </td>
                          <td className="py-3 px-3 whitespace-nowrap align-top">
                            <div className="font-mono font-semibold text-[#0D1014]">
                              {alert.vehicleId}
                            </div>
                            <div className="text-[11px] text-[#64748B] mt-0.5">
                              {alert.subsystem}
                            </div>
                          </td>
                          <td className="py-3 px-3 whitespace-nowrap align-top">
                            <SeverityLabel severity={alert.severity} />
                          </td>
                          <td className="py-3 px-3 align-top max-w-xs">
                            <div className="text-[#0D1014] font-medium line-clamp-1">
                              {alert.title}
                            </div>
                            <div className="text-[11px] font-mono text-[#64748B] mt-0.5 truncate">
                              {alert.dtcCode} · {alert.triggerSensorReading}
                            </div>
                          </td>
                          <td className="py-3 pl-3 pr-6 text-right whitespace-nowrap align-top">
                            <div className="flex justify-end">
                              <AlertLifecycleLabel status={alert.lifecycleStatus} />
                            </div>
                            <div className="font-mono tabular-nums text-[11px] text-[#94A3B8] mt-0.5">
                              {formatDurationMinutes(alert.durationMinutes)}
                            </div>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </Panel>
        </div>

        <div className="xl:col-span-5 min-w-0 xl:sticky xl:top-6">
          <AlertInspectorPanel
            alert={selectedAlert}
            isSampleData={data.isSampleData}
            onInspectVehicle={onInspectVehicle}
            onUpdateStatus={onUpdateAlertStatus}
          />
        </div>
      </div>
    </div>
  );
}
