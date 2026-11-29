import { useMemo, useState } from 'react';
import {
  Activity,
  AlertTriangle,
  ArrowUpRight,
  BatteryCharging,
  CheckCircle2,
  Clock,
  Cog,
  Disc,
  Droplets,
  Flame,
  Gauge,
  OctagonAlert,
  RotateCcw,
  ShieldAlert,
  Thermometer,
  Truck,
  Zap,
} from 'lucide-react';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type {
  BackendAlert,
  BackendAlertEventType,
  BackendHealthStatus,
  BackendSeverity,
  BackendVehicle,
  BackendVehicleHistoryResponse,
} from '../types/athenaApi';
import type { NavigationTab } from '../types/athena';
import { EmptyState } from './common/StateViews';

interface Props {
  activeTab: NavigationTab;
  vehicles: BackendVehicle[];
  alerts: BackendAlert[];
  selectedVehicleId: string;
  history: BackendVehicleHistoryResponse | null;
  alertVehicleFilter: string;
  alertSeverityFilter: string;
  onSelectVehicle: (id: string) => void;
  onAlertVehicleFilterChange: (id: string) => void;
  onAlertSeverityFilterChange: (severity: string) => void;
  onOpenVehicleAlerts: (id: string) => void;
}

const STATUS_META: Record<
  BackendHealthStatus,
  {
    label: string;
    hex: string;
    textClass: string;
    bgClass: string;
    borderClass: string;
    barClass: string;
  }
> = {
  HEALTHY: {
    label: 'Healthy',
    hex: '#10B981',
    textClass: 'text-[#34D399]',
    bgClass: 'bg-[#10B981]/10',
    borderClass: 'border-[#10B981]/25',
    barClass: 'bg-[#10B981]',
  },
  WARNING: {
    label: 'Warning',
    hex: '#F59E0B',
    textClass: 'text-[#FBBF24]',
    bgClass: 'bg-[#F59E0B]/10',
    borderClass: 'border-[#F59E0B]/25',
    barClass: 'bg-[#F59E0B]',
  },
  CRITICAL: {
    label: 'Critical',
    hex: '#EF4444',
    textClass: 'text-[#F87171]',
    bgClass: 'bg-[#EF4444]/12',
    borderClass: 'border-[#EF4444]/30',
    barClass: 'bg-[#EF4444]',
  },
  DATA_INVALID: {
    label: 'Invalid Data',
    hex: '#64748B',
    textClass: 'text-[#94A3B8]',
    bgClass: 'bg-white/[0.06]',
    borderClass: 'border-white/[0.12]',
    barClass: 'bg-[#64748B]',
  },
};

function getStatusMeta(status: string) {
  if (status === 'HEALTHY' || status === 'WARNING' || status === 'CRITICAL') {
    return STATUS_META[status];
  }
  return STATUS_META.DATA_INVALID;
}

function StatusBadge({ status }: { status: string }) {
  const meta = getStatusMeta(status);
  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-[11px] font-mono font-medium border ${meta.bgClass} ${meta.textClass} ${meta.borderClass} whitespace-nowrap`}
    >
      <span
        className="w-1.5 h-1.5 rounded-full shrink-0"
        style={{ backgroundColor: meta.hex }}
        aria-hidden="true"
      />
      <span>{meta.label}</span>
    </span>
  );
}

function SeverityBadge({ severity }: { severity: BackendSeverity }) {
  if (severity === 'CRITICAL') {
    return (
      <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-[11px] font-mono font-medium bg-[#EF4444]/12 text-[#F87171] border border-[#EF4444]/30 whitespace-nowrap">
        <OctagonAlert className="w-3 h-3 text-[#EF4444]" aria-hidden="true" />
        <span>CRITICAL</span>
      </span>
    );
  }
  if (severity === 'WARNING') {
    return (
      <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-[11px] font-mono font-medium bg-[#F59E0B]/10 text-[#FBBF24] border border-[#F59E0B]/25 whitespace-nowrap">
        <AlertTriangle className="w-3 h-3 text-[#F59E0B]" aria-hidden="true" />
        <span>WARNING</span>
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-[11px] font-mono font-medium bg-[#3B82F6]/10 text-[#93C5FD] border border-[#3B82F6]/25 whitespace-nowrap">
      <span>INFO</span>
    </span>
  );
}

function LifecycleBadge({ eventType }: { eventType: BackendAlertEventType }) {
  if (eventType === 'NEW') {
    return (
      <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[11px] font-mono font-semibold bg-[#EF4444]/15 text-[#FCA5A5] border border-[#EF4444]/30 whitespace-nowrap">
        <span className="w-1.5 h-1.5 rounded-full bg-[#EF4444]" aria-hidden="true" />
        <span>NEW</span>
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[11px] font-mono font-medium bg-[#10B981]/10 text-[#6EE7B7] border border-[#10B981]/20 whitespace-nowrap">
      <CheckCircle2 className="w-3 h-3 text-[#10B981]" aria-hidden="true" />
      <span>RESOLVED</span>
    </span>
  );
}

function formatNum(value: number | undefined | null, digits = 1): string {
  return value == null || !Number.isFinite(value) ? '—' : value.toFixed(digits);
}

function formatTimestamp(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  const month = date.toLocaleString('en-US', { month: 'short', timeZone: 'UTC' });
  const day = String(date.getUTCDate()).padStart(2, '0');
  const hh = String(date.getUTCHours()).padStart(2, '0');
  const mm = String(date.getUTCMinutes()).padStart(2, '0');
  const ss = String(date.getUTCSeconds()).padStart(2, '0');
  return `${month} ${day}, ${hh}:${mm}:${ss} UTC`;
}

function formatShortTime(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  const hh = String(date.getUTCHours()).padStart(2, '0');
  const mm = String(date.getUTCMinutes()).padStart(2, '0');
  return `${hh}:${mm}`;
}

function formatIssueTitle(issueId: string): string {
  return issueId
    .split('_')
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1).toLowerCase())
    .join(' ');
}

function ChartTooltip({
  active,
  payload,
  label,
}: {
  active?: boolean;
  payload?: { name: string; value: number | string; color?: string }[];
  label?: string;
}) {
  if (!active || !payload?.length) return null;
  return (
    <div className="bg-[#16191F] border border-white/[0.14] rounded-xl px-3.5 py-2.5 text-xs shadow-2xl">
      {label && (
        <div className="font-mono text-[11px] text-[#8A94A6] pb-1.5 mb-1.5 border-b border-white/[0.08]">
          {label}
        </div>
      )}
      <div className="space-y-1 font-mono tabular-nums">
        {payload.map((entry, i) => (
          <div key={`${entry.name}-${i}`} className="flex items-center justify-between gap-5">
            <span className="flex items-center gap-2 text-[#9CA3AF] font-sans">
              {entry.color && (
                <span
                  className="w-2 h-2 rounded-full shrink-0"
                  style={{ backgroundColor: entry.color }}
                />
              )}
              <span>{entry.name}</span>
            </span>
            <span className="text-[#F4F5F7] font-semibold">
              {typeof entry.value === 'number' ? entry.value.toFixed(1) : entry.value}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}

/* ============================================================================
 * 1. FLEET OVERVIEW
 * ========================================================================== */

function FleetOverviewSection({
  vehicles,
  alerts,
  onSelectVehicle,
  onOpenVehicleAlerts,
}: Props) {
  const validScores = vehicles
    .map((v) => v.health_score)
    .filter((s): s is number => s != null && Number.isFinite(s));

  const avgScore = validScores.length
    ? validScores.reduce((sum, s) => sum + s, 0) / validScores.length
    : null;

  const healthyCount = vehicles.filter((v) => v.status === 'HEALTHY').length;
  const warningCount = vehicles.filter((v) => v.status === 'WARNING').length;
  const criticalCount = vehicles.filter((v) => v.status === 'CRITICAL').length;

  const activeIssuesList = useMemo(() => {
    return vehicles.flatMap((v) =>
      Object.entries(v.active_issues ?? {}).map(([issueId, issue]) => ({
        assetId: v.asset_id,
        makeModel: v.telemetry.make_model,
        issueId,
        severity: issue.severity,
        message: issue.message,
        timestamp: v.timestamp,
      }))
    );
  }, [vehicles]);

  const openNewAlertsCount = useMemo(
    () => alerts.filter((a) => a.event_type === 'NEW').length,
    [alerts]
  );

  const scoreChartData = useMemo(() => {
    return [...vehicles]
      .sort((a, b) => (a.health_score ?? 101) - (b.health_score ?? 101))
      .map((v) => ({
        asset_id: v.asset_id,
        score: v.health_score ?? 0,
        status: v.status,
        fill: getStatusMeta(v.status).hex,
      }));
  }, [vehicles]);

  const distributionData = [
    { name: 'Healthy', count: healthyCount, fill: '#10B981' },
    { name: 'Warning', count: warningCount, fill: '#F59E0B' },
    { name: 'Critical', count: criticalCount, fill: '#EF4444' },
  ];

  const totalUnits = vehicles.length || 1;

  return (
    <div className="space-y-6">
      {/* Page Title Bar */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-2">
        <div>
          <p className="text-[11px] font-mono uppercase tracking-[0.16em] text-[#8A94A6]">
            Fleet Telemetry &amp; Rule Engine
          </p>
          <h1 className="mt-1 text-2xl sm:text-[26px] font-bold tracking-tight text-[#F4F5F7]">
            Fleet Overview
          </h1>
        </div>
        <p className="text-xs text-[#8A94A6]">
          Real-time deterministic health scoring across {vehicles.length} monitored units
        </p>
      </div>

      {/* Unified Fleet Summary Strip */}
      <section
        aria-label="Fleet summary metrics"
        className="surface-panel grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 divide-y sm:divide-y-0 sm:divide-x divide-white/[0.08]"
      >
        <div className="p-5 flex flex-col justify-between">
          <div className="flex items-center justify-between text-xs text-[#8A94A6]">
            <span>Monitored Fleet</span>
            <Truck className="w-4 h-4 text-[#5A6475]" aria-hidden="true" />
          </div>
          <div className="mt-3 flex items-baseline justify-between gap-2">
            <span className="font-mono tabular-nums text-3xl font-bold text-[#F4F5F7]">
              {vehicles.length}
            </span>
            <span className="font-mono text-xs text-[#8A94A6]">units online</span>
          </div>
        </div>

        <div className="p-5 flex flex-col justify-between">
          <div className="flex items-center justify-between text-xs text-[#8A94A6]">
            <span>Average Fleet Health</span>
            <Activity className="w-4 h-4 text-[#10B981]" aria-hidden="true" />
          </div>
          <div className="mt-3 flex items-baseline justify-between gap-2">
            <div className="font-mono tabular-nums">
              <span className="text-3xl font-bold text-[#F4F5F7]">
                {avgScore != null ? avgScore.toFixed(1) : '—'}
              </span>
              <span className="text-xs text-[#5A6475] ml-1">/ 100</span>
            </div>
            <span className="font-mono text-xs text-[#34D399]">
              {healthyCount} healthy
            </span>
          </div>
        </div>

        <div className="p-5 flex flex-col justify-between">
          <div className="flex items-center justify-between text-xs text-[#8A94A6]">
            <span>Condition Breakdown</span>
            <Gauge className="w-4 h-4 text-[#F59E0B]" aria-hidden="true" />
          </div>
          <div className="mt-3 flex items-center gap-4 font-mono tabular-nums text-sm">
            <div>
              <span className="text-xl font-bold text-[#34D399]">{healthyCount}</span>
              <span className="text-[11px] text-[#8A94A6] ml-1">OK</span>
            </div>
            <span className="text-white/[0.12]">/</span>
            <div>
              <span className="text-xl font-bold text-[#FBBF24]">{warningCount}</span>
              <span className="text-[11px] text-[#8A94A6] ml-1">Warn</span>
            </div>
            <span className="text-white/[0.12]">/</span>
            <div>
              <span className="text-xl font-bold text-[#F87171]">{criticalCount}</span>
              <span className="text-[11px] text-[#8A94A6] ml-1">Crit</span>
            </div>
          </div>
        </div>

        <div className="p-5 flex flex-col justify-between">
          <div className="flex items-center justify-between text-xs text-[#8A94A6]">
            <span>Active Rule Faults</span>
            <ShieldAlert className="w-4 h-4 text-[#EF4444]" aria-hidden="true" />
          </div>
          <div className="mt-3 flex items-baseline justify-between gap-2">
            <span className="font-mono tabular-nums text-3xl font-bold text-[#F4F5F7]">
              {activeIssuesList.length}
            </span>
            <span className="font-mono text-xs text-[#8A94A6]">
              {openNewAlertsCount} NEW alert events
            </span>
          </div>
        </div>
      </section>

      {/* 5-Vehicle Telemetry Matrix */}
      <section aria-label="Monitored vehicles" className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-[#F4F5F7]">
            Monitored Units
          </h2>
          <span className="text-xs text-[#8A94A6]">
            Click any unit to inspect live sensors &amp; history
          </span>
        </div>

        {vehicles.length === 0 ? (
          <div className="surface-panel">
            <EmptyState
              title="No vehicles reporting"
              description="Start the Condense telemetry simulator and Kafka consumer to populate vehicle health records."
            />
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3.5">
            {vehicles.map((vehicle) => {
              const meta = getStatusMeta(vehicle.status);
              const score = vehicle.health_score;
              const issues = Object.entries(vehicle.active_issues ?? {});
              const primaryIssue = issues[0];

              return (
                <button
                  key={vehicle.asset_id}
                  type="button"
                  onClick={() => onSelectVehicle(vehicle.asset_id)}
                  className="surface-panel p-4 text-left hover:bg-[#16191F] hover:border-white/[0.16] transition-all duration-150 flex flex-col justify-between gap-4 group cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3B82F6]"
                >
                  <div className="space-y-2.5 w-full">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-mono text-xs font-bold text-[#F4F5F7] group-hover:text-[#60A5FA] transition-colors">
                        {vehicle.asset_id}
                      </span>
                      <StatusBadge status={vehicle.status} />
                    </div>

                    <p className="text-xs text-[#8A94A6] truncate">
                      {vehicle.telemetry.make_model ?? 'Simulated Fleet Unit'}
                    </p>
                  </div>

                  <div className="space-y-2.5 w-full">
                    <div className="flex items-baseline justify-between font-mono tabular-nums">
                      <span className={`text-2xl font-bold ${meta.textClass}`}>
                        {score != null ? Math.round(score) : '—'}
                      </span>
                      <span className="text-[11px] text-[#5A6475]">/ 100</span>
                    </div>

                    <div className="h-1.5 w-full bg-white/[0.06] rounded-full overflow-hidden">
                      <div
                        className={`h-full rounded-full transition-all duration-300 ${meta.barClass}`}
                        style={{
                          width: `${score != null ? Math.max(4, Math.min(100, score)) : 0}%`,
                        }}
                      />
                    </div>

                    <div className="pt-1 border-t border-white/[0.06] flex items-center justify-between gap-2 text-[11px]">
                      {primaryIssue ? (
                        <span className="text-[#D1D5DB] truncate font-medium">
                          {formatIssueTitle(primaryIssue[0])}
                          {issues.length > 1 ? ` (+${issues.length - 1})` : ''}
                        </span>
                      ) : (
                        <span className="text-[#5A6475]">All rules nominal</span>
                      )}
                      <ArrowUpRight
                        className="w-3.5 h-3.5 text-[#5A6475] group-hover:text-[#F4F5F7] shrink-0 transition-colors"
                        aria-hidden="true"
                      />
                    </div>
                  </div>
                </button>
              );
            })}
          </div>
        )}
      </section>

      {/* Fleet Charts Row */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5 items-stretch">
        {/* Left: Fleet Status Distribution */}
        <section className="xl:col-span-5 surface-panel p-5 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between gap-2">
              <h2 className="text-sm font-semibold text-[#F4F5F7]">
                Fleet Status Distribution
              </h2>
              <span className="font-mono text-xs text-[#8A94A6]">
                {vehicles.length} units
              </span>
            </div>
            <p className="text-xs text-[#8A94A6] mt-0.5">
              Current condition breakdown by health threshold
            </p>
          </div>

          {/* Stacked Proportion Bar */}
          <div className="my-4">
            <div className="h-2 w-full bg-white/[0.05] rounded-full overflow-hidden flex gap-0.5">
              {healthyCount > 0 && (
                <div
                  className="bg-[#10B981] h-full"
                  style={{ width: `${(healthyCount / totalUnits) * 100}%` }}
                />
              )}
              {warningCount > 0 && (
                <div
                  className="bg-[#F59E0B] h-full"
                  style={{ width: `${(warningCount / totalUnits) * 100}%` }}
                />
              )}
              {criticalCount > 0 && (
                <div
                  className="bg-[#EF4444] h-full"
                  style={{ width: `${(criticalCount / totalUnits) * 100}%` }}
                />
              )}
            </div>
          </div>

          <div className="h-44 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={distributionData}
                margin={{ top: 8, right: 8, left: -24, bottom: 0 }}
                barCategoryGap="32%"
              >
                <CartesianGrid
                  strokeDasharray="3 4"
                  vertical={false}
                  stroke="rgba(255,255,255,0.06)"
                />
                <XAxis
                  dataKey="name"
                  tick={{ fill: '#8A94A6', fontSize: 11 }}
                  axisLine={{ stroke: 'rgba(255,255,255,0.08)' }}
                  tickLine={false}
                />
                <YAxis
                  allowDecimals={false}
                  tick={{
                    fill: '#5A6475',
                    fontSize: 11,
                    fontFamily: 'IBM Plex Mono, monospace',
                  }}
                  axisLine={false}
                  tickLine={false}
                />
                <Tooltip
                  cursor={{ fill: 'rgba(255,255,255,0.03)' }}
                  content={<ChartTooltip />}
                />
                <Bar
                  dataKey="count"
                  name="Vehicles"
                  radius={[6, 6, 0, 0]}
                  maxBarSize={44}
                  isAnimationActive={false}
                >
                  {distributionData.map((entry) => (
                    <Cell key={entry.name} fill={entry.fill} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="mt-4 pt-3 border-t border-white/[0.06] grid grid-cols-3 gap-2 text-xs">
            {distributionData.map((item) => (
              <div key={item.name} className="flex items-center justify-between px-2 py-1 rounded bg-white/[0.02]">
                <span className="flex items-center gap-1.5 text-[#8A94A6]">
                  <span
                    className="w-2 h-2 rounded-full"
                    style={{ backgroundColor: item.fill }}
                  />
                  <span>{item.name}</span>
                </span>
                <span className="font-mono tabular-nums font-semibold text-[#F4F5F7]">
                  {item.count}
                </span>
              </div>
            ))}
          </div>
        </section>

        {/* Right: Vehicle Health Score Comparison */}
        <section className="xl:col-span-7 surface-panel p-5 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between gap-2">
              <h2 className="text-sm font-semibold text-[#F4F5F7]">
                Health Score by Vehicle
              </h2>
              <span className="font-mono text-xs text-[#8A94A6]">0 – 100 scale</span>
            </div>
            <p className="text-xs text-[#8A94A6] mt-0.5">
              Sorted ascending by health score to surface lowest-scoring assets first
            </p>
          </div>

          <div className="h-64 w-full mt-4">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={scoreChartData}
                layout="vertical"
                margin={{ top: 4, right: 20, left: 10, bottom: 4 }}
                barCategoryGap="26%"
              >
                <CartesianGrid
                  strokeDasharray="3 4"
                  horizontal={false}
                  stroke="rgba(255,255,255,0.06)"
                />
                <XAxis
                  type="number"
                  domain={[0, 100]}
                  tick={{
                    fill: '#5A6475',
                    fontSize: 11,
                    fontFamily: 'IBM Plex Mono, monospace',
                  }}
                  axisLine={{ stroke: 'rgba(255,255,255,0.08)' }}
                  tickLine={false}
                />
                <YAxis
                  type="category"
                  dataKey="asset_id"
                  width={92}
                  tick={{
                    fill: '#D1D5DB',
                    fontSize: 11,
                    fontFamily: 'IBM Plex Mono, monospace',
                  }}
                  axisLine={false}
                  tickLine={false}
                />
                <Tooltip
                  cursor={{ fill: 'rgba(255,255,255,0.03)' }}
                  content={<ChartTooltip />}
                />
                <Bar
                  dataKey="score"
                  name="Health Score"
                  radius={[0, 6, 6, 0]}
                  maxBarSize={24}
                  isAnimationActive={false}
                >
                  {scoreChartData.map((entry) => (
                    <Cell key={entry.asset_id} fill={entry.fill} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>

      {/* Active Fault Register */}
      <section className="surface-panel overflow-hidden">
        <div className="px-5 py-4 border-b border-white/[0.08] flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-sm font-semibold text-[#F4F5F7]">
              Active Fault Register
            </h2>
            <p className="text-xs text-[#8A94A6] mt-0.5">
              Conditions currently triggered by the rules-based vehicle health engine
            </p>
          </div>
          <span className="font-mono text-xs text-[#8A94A6]">
            {activeIssuesList.length} active
          </span>
        </div>

        {activeIssuesList.length === 0 ? (
          <EmptyState
            title="No active faults across the fleet"
            description="All monitored vehicles are currently operating within configured rule thresholds."
          />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-white/[0.06] bg-white/[0.02] text-[11px] font-mono uppercase tracking-wider text-[#8A94A6]">
                  <th className="py-3 pl-5 pr-3">Vehicle</th>
                  <th className="py-3 px-3">Severity</th>
                  <th className="py-3 px-3">Rule / Condition</th>
                  <th className="py-3 px-3">Description</th>
                  <th className="py-3 pl-3 pr-5 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/[0.06] text-xs">
                {activeIssuesList.map((item) => (
                  <tr
                    key={`${item.assetId}-${item.issueId}`}
                    className="hover:bg-white/[0.025] transition-colors"
                  >
                    <td className="py-3.5 pl-5 pr-3 whitespace-nowrap">
                      <button
                        type="button"
                        onClick={() => onSelectVehicle(item.assetId)}
                        className="font-mono font-semibold text-[#60A5FA] hover:underline cursor-pointer"
                      >
                        {item.assetId}
                      </button>
                      {item.makeModel && (
                        <div className="text-[11px] text-[#5A6475] mt-0.5">
                          {item.makeModel}
                        </div>
                      )}
                    </td>
                    <td className="py-3.5 px-3 whitespace-nowrap">
                      <SeverityBadge severity={item.severity} />
                    </td>
                    <td className="py-3.5 px-3 font-mono text-[#D1D5DB] whitespace-nowrap">
                      {formatIssueTitle(item.issueId)}
                    </td>
                    <td className="py-3.5 px-3 text-[#9CA3AF] max-w-md">
                      {item.message}
                    </td>
                    <td className="py-3.5 pl-3 pr-5 text-right whitespace-nowrap">
                      <div className="inline-flex items-center gap-3">
                        <button
                          type="button"
                          onClick={() => onSelectVehicle(item.assetId)}
                          className="text-xs font-medium text-[#8A94A6] hover:text-[#F4F5F7] transition-colors cursor-pointer"
                        >
                          Inspect
                        </button>
                        <button
                          type="button"
                          onClick={() => onOpenVehicleAlerts(item.assetId)}
                          className="inline-flex items-center gap-1 text-xs font-medium text-[#60A5FA] hover:text-[#93C5FD] transition-colors cursor-pointer"
                        >
                          <span>Alerts</span>
                          <ArrowUpRight className="w-3.5 h-3.5" aria-hidden="true" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

/* ============================================================================
 * 2. VEHICLE EXPLORER
 * ========================================================================== */

type HistoryChartTab = 'health' | 'thermal' | 'powertrain' | 'electrical';

function VehicleExplorerSection({
  vehicles,
  selectedVehicleId,
  onSelectVehicle,
  history,
  onOpenVehicleAlerts,
}: Props) {
  const [chartTab, setChartTab] = useState<HistoryChartTab>('health');

  const vehicle = useMemo(
    () => vehicles.find((v) => v.asset_id === selectedVehicleId) ?? vehicles[0],
    [vehicles, selectedVehicleId]
  );

  const historySeries = useMemo(() => {
    const records = history?.records ?? [];
    // Backend returns newest-first or chronological; sort ascending by timestamp
    return [...records]
      .sort((a, b) => a.timestamp.localeCompare(b.timestamp))
      .slice(-60)
      .map((r) => ({
        time: formatShortTime(r.timestamp),
        fullTime: formatTimestamp(r.timestamp),
        health_score: r.health_score ?? null,
        engine_temp_c: r.telemetry.engine?.engine_temp_c ?? null,
        coolant_temp_c: r.telemetry.engine?.coolant_temp_c ?? null,
        transmission_temp_c: r.telemetry.transmission?.transmission_temp_c ?? null,
        oil_pressure_psi: r.telemetry.engine?.oil_pressure_psi ?? null,
        engine_rpm: r.telemetry.engine?.engine_rpm ?? null,
        battery_voltage: r.telemetry.electrical?.battery_voltage ?? null,
        coolant_level_pct: r.telemetry.cooling?.coolant_level_pct ?? null,
      }));
  }, [history]);

  if (!vehicle) {
    return (
      <div className="surface-panel">
        <EmptyState
          title="No vehicle data available"
          description="Select an active vehicle once telemetry arrives from the backend."
        />
      </div>
    );
  }

  const meta = getStatusMeta(vehicle.status);
  const activeIssues = Object.entries(vehicle.active_issues ?? {});
  const dtcs = vehicle.telemetry.diagnostic_trouble_codes ?? [];

  const telemetryMetrics = [
    {
      label: 'Engine Temp',
      value: vehicle.telemetry.engine?.engine_temp_c,
      unit: '°C',
      digits: 1,
      icon: Thermometer,
      warn: (v: number) => v >= 100,
      crit: (v: number) => v >= 108,
    },
    {
      label: 'Oil Pressure',
      value: vehicle.telemetry.engine?.oil_pressure_psi,
      unit: 'PSI',
      digits: 1,
      icon: Gauge,
      warn: (v: number) => v <= 28,
      crit: (v: number) => v <= 20,
    },
    {
      label: 'Battery Voltage',
      value: vehicle.telemetry.electrical?.battery_voltage,
      unit: 'V',
      digits: 2,
      icon: BatteryCharging,
      warn: (v: number) => v <= 12.2,
      crit: (v: number) => v <= 11.8,
    },
    {
      label: 'Coolant Level',
      value: vehicle.telemetry.cooling?.coolant_level_pct,
      unit: '%',
      digits: 0,
      icon: Droplets,
      warn: (v: number) => v <= 70,
      crit: (v: number) => v <= 55,
    },
    {
      label: 'Engine RPM',
      value: vehicle.telemetry.engine?.engine_rpm,
      unit: 'RPM',
      digits: 0,
      icon: Zap,
      warn: (v: number) => v >= 3200,
      crit: (v: number) => v >= 4000,
    },
    {
      label: 'Engine Load',
      value: vehicle.telemetry.engine?.engine_load_pct,
      unit: '%',
      digits: 0,
      icon: Cog,
      warn: (v: number) => v >= 85,
      crit: (v: number) => v >= 95,
    },
    {
      label: 'Coolant Temp',
      value: vehicle.telemetry.engine?.coolant_temp_c,
      unit: '°C',
      digits: 1,
      icon: Thermometer,
      warn: (v: number) => v >= 98,
      crit: (v: number) => v >= 105,
    },
    {
      label: 'Oil Temp',
      value: vehicle.telemetry.engine?.oil_temp_c,
      unit: '°C',
      digits: 1,
      icon: Flame,
      warn: (v: number) => v >= 115,
      crit: (v: number) => v >= 125,
    },
    {
      label: 'Transmission Temp',
      value: vehicle.telemetry.transmission?.transmission_temp_c,
      unit: '°C',
      digits: 1,
      icon: Flame,
      warn: (v: number) => v >= 100,
      crit: (v: number) => v >= 112,
    },
    {
      label: 'Front Brake Temp',
      value: vehicle.telemetry.brakes?.brake_temp_front_c,
      unit: '°C',
      digits: 1,
      icon: Disc,
      warn: (v: number) => v >= 220,
      crit: (v: number) => v >= 280,
    },
    {
      label: 'Rear Brake Temp',
      value: vehicle.telemetry.brakes?.brake_temp_rear_c,
      unit: '°C',
      digits: 1,
      icon: Disc,
      warn: (v: number) => v >= 220,
      crit: (v: number) => v >= 280,
    },
    {
      label: 'Odometer',
      value: vehicle.telemetry.odometer_km,
      unit: 'km',
      digits: 0,
      icon: Truck,
      warn: () => false,
      crit: () => false,
    },
  ];

  return (
    <div className="space-y-6">
      {/* Header + Quick Vehicle Pill Switcher */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <p className="text-[11px] font-mono uppercase tracking-[0.16em] text-[#8A94A6]">
            Individual Asset Diagnostics
          </p>
          <h1 className="mt-1 text-2xl sm:text-[26px] font-bold tracking-tight text-[#F4F5F7]">
            Vehicle Explorer
          </h1>
        </div>

        {/* Instant 5-Vehicle Pill Bar */}
        <div
          role="tablist"
          aria-label="Select vehicle to inspect"
          className="flex flex-wrap items-center gap-1.5 p-1.5 rounded-xl bg-[#111317] border border-white/[0.08]"
        >
          {vehicles.map((v) => {
            const isSelected = v.asset_id === vehicle.asset_id;
            const vMeta = getStatusMeta(v.status);
            return (
              <button
                key={v.asset_id}
                type="button"
                role="tab"
                aria-selected={isSelected}
                onClick={() => onSelectVehicle(v.asset_id)}
                className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-lg font-mono text-xs transition-all cursor-pointer ${
                  isSelected
                    ? 'bg-[#1E222B] text-[#F4F5F7] font-semibold border border-white/[0.12]'
                    : 'text-[#8A94A6] hover:text-[#F4F5F7] border border-transparent'
                }`}
              >
                <span
                  className="w-2 h-2 rounded-full shrink-0"
                  style={{ backgroundColor: vMeta.hex }}
                  aria-hidden="true"
                />
                <span>{v.asset_id}</span>
                {v.health_score != null && (
                  <span className={`text-[11px] ${vMeta.textClass}`}>
                    {Math.round(v.health_score)}
                  </span>
                )}
              </button>
            );
          })}
        </div>
      </div>

      {/* Vehicle Identity & Health Score Banner */}
      <section className="surface-panel p-5 sm:p-6 grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
        <div className="lg:col-span-7 space-y-2">
          <div className="flex flex-wrap items-center gap-3">
            <h2 className="font-mono text-xl sm:text-2xl font-bold text-[#F4F5F7]">
              {vehicle.asset_id}
            </h2>
            <StatusBadge status={vehicle.status} />
          </div>

          <p className="text-sm text-[#9CA3AF]">
            {vehicle.telemetry.make_model ?? 'Simulated Commercial Vehicle'}
            {vehicle.telemetry.device_id ? ` · Device ${vehicle.telemetry.device_id}` : ''}
          </p>

          <div className="pt-1 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs font-mono text-[#8A94A6]">
            <span>Last frame: {formatTimestamp(vehicle.timestamp)}</span>
            <span>·</span>
            <span>
              {activeIssues.length} active {activeIssues.length === 1 ? 'rule fault' : 'rule faults'}
            </span>
          </div>
        </div>

        <div className="lg:col-span-5 lg:border-l lg:border-white/[0.08] lg:pl-6 flex flex-col justify-between gap-3">
          <div className="flex items-baseline justify-between">
            <span className="text-xs font-medium text-[#8A94A6]">Health Score</span>
            <div className="font-mono tabular-nums">
              <span className={`text-3xl font-bold ${meta.textClass}`}>
                {vehicle.health_score != null ? vehicle.health_score.toFixed(1) : '—'}
              </span>
              <span className="text-xs text-[#5A6475] ml-1">/ 100</span>
            </div>
          </div>

          <div className="h-2 w-full bg-white/[0.06] rounded-full overflow-hidden">
            <div
              className={`h-full rounded-full transition-all duration-300 ${meta.barClass}`}
              style={{
                width: `${
                  vehicle.health_score != null
                    ? Math.max(4, Math.min(100, vehicle.health_score))
                    : 0
                }%`,
              }}
            />
          </div>

          <div className="flex items-center justify-between text-xs">
            <span className="text-[#5A6475] font-mono">
              {history?.count ?? 0} historical snapshots
            </span>
            <button
              type="button"
              onClick={() => onOpenVehicleAlerts(vehicle.asset_id)}
              className="inline-flex items-center gap-1 font-medium text-[#60A5FA] hover:text-[#93C5FD] transition-colors cursor-pointer"
            >
              <span>View Alert History</span>
              <ArrowUpRight className="w-3.5 h-3.5" aria-hidden="true" />
            </button>
          </div>
        </div>
      </section>

      {/* Active Issues Callout (Visible immediately if issues exist) */}
      {activeIssues.length > 0 && (
        <section
          aria-label="Active vehicle issues"
          className="rounded-2xl border border-[#EF4444]/25 bg-[#EF4444]/[0.05] p-5 space-y-3"
        >
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <ShieldAlert className="w-4 h-4 text-[#EF4444]" aria-hidden="true" />
              <h3 className="text-xs font-mono uppercase tracking-wider font-semibold text-[#FCA5A5]">
                Active Rule Violations ({activeIssues.length})
              </h3>
            </div>
            <button
              type="button"
              onClick={() => onOpenVehicleAlerts(vehicle.asset_id)}
              className="text-xs text-[#FCA5A5] hover:underline cursor-pointer"
            >
              Open in Alert Center →
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {activeIssues.map(([issueId, issue]) => (
              <div
                key={issueId}
                className="rounded-xl bg-[#111317] border border-white/[0.08] p-3.5 flex items-start justify-between gap-3"
              >
                <div className="space-y-1 min-w-0">
                  <div className="font-mono text-xs font-semibold text-[#F4F5F7]">
                    {formatIssueTitle(issueId)}
                  </div>
                  <p className="text-xs text-[#9CA3AF] leading-relaxed">
                    {issue.message}
                  </p>
                </div>
                <SeverityBadge severity={issue.severity} />
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Current Telemetry Grid */}
      <section aria-label="Current sensor readings" className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-[#F4F5F7]">
            Current Telemetry Readings
          </h3>
          {dtcs.length > 0 && (
            <div className="flex items-center gap-2">
              <span className="text-xs text-[#8A94A6]">DTCs:</span>
              {dtcs.map((code) => (
                <span
                  key={code}
                  className="px-2 py-0.5 rounded font-mono text-xs bg-[#F59E0B]/12 text-[#FBBF24] border border-[#F59E0B]/25"
                >
                  {code}
                </span>
              ))}
            </div>
          )}
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-3.5">
          {telemetryMetrics.map((m) => {
            const Icon = m.icon;
            const val = m.value;
            const hasVal = val != null && Number.isFinite(val);
            const isCrit = hasVal && m.crit(val);
            const isWarn = !isCrit && hasVal && m.warn(val);

            const borderClass = isCrit
              ? 'border-[#EF4444]/40 bg-[#EF4444]/[0.05]'
              : isWarn
              ? 'border-[#F59E0B]/35 bg-[#F59E0B]/[0.04]'
              : 'border-white/[0.08] bg-[#111317]';

            const valColor = isCrit
              ? 'text-[#F87171]'
              : isWarn
              ? 'text-[#FBBF24]'
              : 'text-[#F4F5F7]';

            return (
              <div
                key={m.label}
                className={`rounded-xl border p-4 flex flex-col justify-between gap-3 ${borderClass}`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs text-[#8A94A6] truncate">{m.label}</span>
                  <Icon
                    className={`w-3.5 h-3.5 shrink-0 ${
                      isCrit
                        ? 'text-[#EF4444]'
                        : isWarn
                        ? 'text-[#F59E0B]'
                        : 'text-[#5A6475]'
                    }`}
                    aria-hidden="true"
                  />
                </div>

                <div className="flex items-baseline gap-1.5 font-mono tabular-nums">
                  <span className={`text-xl font-bold ${valColor}`}>
                    {hasVal ? val.toFixed(m.digits) : '—'}
                  </span>
                  {hasVal && (
                    <span className="text-xs text-[#5A6475]">{m.unit}</span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Historical Telemetry Visualization */}
      <section className="surface-panel p-5 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h3 className="text-sm font-semibold text-[#F4F5F7]">
              Historical Telemetry Trends · {vehicle.asset_id}
            </h3>
            <p className="text-xs text-[#8A94A6] mt-0.5">
              Recent {historySeries.length} recorded snapshots (UTC)
            </p>
          </div>

          <div
            role="group"
            aria-label="Select telemetry chart series"
            className="inline-flex items-center p-1 rounded-xl bg-[#090A0C] border border-white/[0.08] self-start sm:self-auto"
          >
            {(
              [
                { id: 'health', label: 'Health Score' },
                { id: 'thermal', label: 'Thermal (°C)' },
                { id: 'powertrain', label: 'Oil & RPM' },
                { id: 'electrical', label: 'Battery & Coolant' },
              ] as { id: HistoryChartTab; label: string }[]
            ).map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => setChartTab(tab.id)}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all whitespace-nowrap cursor-pointer ${
                  chartTab === tab.id
                    ? 'bg-[#1A1E26] text-[#F4F5F7] border border-white/[0.1]'
                    : 'text-[#8A94A6] hover:text-[#F4F5F7] border border-transparent'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>

        {historySeries.length === 0 ? (
          <EmptyState
            title="No historical telemetry records"
            description="History snapshots will appear here once /api/vehicles/{asset_id}/history returns recorded points."
          />
        ) : (
          <div className="h-72 w-full">
            {chartTab === 'health' && (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart
                  data={historySeries}
                  margin={{ top: 10, right: 16, left: -16, bottom: 0 }}
                >
                  <defs>
                    <linearGradient id="healthFill" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#10B981" stopOpacity={0.25} />
                      <stop offset="95%" stopColor="#10B981" stopOpacity={0.0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid
                    strokeDasharray="3 4"
                    vertical={false}
                    stroke="rgba(255,255,255,0.06)"
                  />
                  <XAxis
                    dataKey="time"
                    tick={{
                      fill: '#5A6475',
                      fontSize: 11,
                      fontFamily: 'IBM Plex Mono, monospace',
                    }}
                    axisLine={{ stroke: 'rgba(255,255,255,0.08)' }}
                    tickLine={false}
                  />
                  <YAxis
                    domain={[0, 100]}
                    tick={{
                      fill: '#5A6475',
                      fontSize: 11,
                      fontFamily: 'IBM Plex Mono, monospace',
                    }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <Tooltip content={<ChartTooltip />} />
                  <Area
                    type="monotone"
                    dataKey="health_score"
                    name="Health Score"
                    stroke="#10B981"
                    strokeWidth={2}
                    fill="url(#healthFill)"
                    connectNulls
                    isAnimationActive={false}
                  />
                </AreaChart>
              </ResponsiveContainer>
            )}

            {chartTab === 'thermal' && (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart
                  data={historySeries}
                  margin={{ top: 10, right: 16, left: -16, bottom: 0 }}
                >
                  <CartesianGrid
                    strokeDasharray="3 4"
                    vertical={false}
                    stroke="rgba(255,255,255,0.06)"
                  />
                  <XAxis
                    dataKey="time"
                    tick={{
                      fill: '#5A6475',
                      fontSize: 11,
                      fontFamily: 'IBM Plex Mono, monospace',
                    }}
                    axisLine={{ stroke: 'rgba(255,255,255,0.08)' }}
                    tickLine={false}
                  />
                  <YAxis
                    tick={{
                      fill: '#5A6475',
                      fontSize: 11,
                      fontFamily: 'IBM Plex Mono, monospace',
                    }}
                    axisLine={false}
                    tickLine={false}
                    unit="°"
                  />
                  <Tooltip content={<ChartTooltip />} />
                  <Line
                    type="monotone"
                    dataKey="engine_temp_c"
                    name="Engine Temp (°C)"
                    stroke="#EF4444"
                    strokeWidth={2}
                    dot={false}
                    connectNulls
                    isAnimationActive={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="coolant_temp_c"
                    name="Coolant Temp (°C)"
                    stroke="#3B82F6"
                    strokeWidth={2}
                    dot={false}
                    connectNulls
                    isAnimationActive={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="transmission_temp_c"
                    name="Transmission Temp (°C)"
                    stroke="#F59E0B"
                    strokeWidth={2}
                    dot={false}
                    connectNulls
                    isAnimationActive={false}
                  />
                </LineChart>
              </ResponsiveContainer>
            )}

            {chartTab === 'powertrain' && (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart
                  data={historySeries}
                  margin={{ top: 10, right: 12, left: -12, bottom: 0 }}
                >
                  <CartesianGrid
                    strokeDasharray="3 4"
                    vertical={false}
                    stroke="rgba(255,255,255,0.06)"
                  />
                  <XAxis
                    dataKey="time"
                    tick={{
                      fill: '#5A6475',
                      fontSize: 11,
                      fontFamily: 'IBM Plex Mono, monospace',
                    }}
                    axisLine={{ stroke: 'rgba(255,255,255,0.08)' }}
                    tickLine={false}
                  />
                  <YAxis
                    yAxisId="psi"
                    tick={{
                      fill: '#5A6475',
                      fontSize: 11,
                      fontFamily: 'IBM Plex Mono, monospace',
                    }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <YAxis
                    yAxisId="rpm"
                    orientation="right"
                    tick={{
                      fill: '#5A6475',
                      fontSize: 11,
                      fontFamily: 'IBM Plex Mono, monospace',
                    }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <Tooltip content={<ChartTooltip />} />
                  <Line
                    yAxisId="psi"
                    type="monotone"
                    dataKey="oil_pressure_psi"
                    name="Oil Pressure (PSI)"
                    stroke="#3B82F6"
                    strokeWidth={2}
                    dot={false}
                    connectNulls
                    isAnimationActive={false}
                  />
                  <Line
                    yAxisId="rpm"
                    type="monotone"
                    dataKey="engine_rpm"
                    name="Engine RPM"
                    stroke="#10B981"
                    strokeWidth={2}
                    dot={false}
                    connectNulls
                    isAnimationActive={false}
                  />
                </LineChart>
              </ResponsiveContainer>
            )}

            {chartTab === 'electrical' && (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart
                  data={historySeries}
                  margin={{ top: 10, right: 12, left: -12, bottom: 0 }}
                >
                  <CartesianGrid
                    strokeDasharray="3 4"
                    vertical={false}
                    stroke="rgba(255,255,255,0.06)"
                  />
                  <XAxis
                    dataKey="time"
                    tick={{
                      fill: '#5A6475',
                      fontSize: 11,
                      fontFamily: 'IBM Plex Mono, monospace',
                    }}
                    axisLine={{ stroke: 'rgba(255,255,255,0.08)' }}
                    tickLine={false}
                  />
                  <YAxis
                    yAxisId="volt"
                    domain={['auto', 'auto']}
                    tick={{
                      fill: '#5A6475',
                      fontSize: 11,
                      fontFamily: 'IBM Plex Mono, monospace',
                    }}
                    axisLine={false}
                    tickLine={false}
                    unit="V"
                  />
                  <YAxis
                    yAxisId="pct"
                    orientation="right"
                    domain={[0, 100]}
                    tick={{
                      fill: '#5A6475',
                      fontSize: 11,
                      fontFamily: 'IBM Plex Mono, monospace',
                    }}
                    axisLine={false}
                    tickLine={false}
                    unit="%"
                  />
                  <Tooltip content={<ChartTooltip />} />
                  <Line
                    yAxisId="volt"
                    type="monotone"
                    dataKey="battery_voltage"
                    name="Battery Voltage (V)"
                    stroke="#F59E0B"
                    strokeWidth={2}
                    dot={false}
                    connectNulls
                    isAnimationActive={false}
                  />
                  <Line
                    yAxisId="pct"
                    type="monotone"
                    dataKey="coolant_level_pct"
                    name="Coolant Level (%)"
                    stroke="#10B981"
                    strokeWidth={2}
                    dot={false}
                    connectNulls
                    isAnimationActive={false}
                  />
                </LineChart>
              </ResponsiveContainer>
            )}
          </div>
        )}
      </section>

      {/* Recent Telemetry Log Table */}
      <section className="surface-panel overflow-hidden">
        <div className="px-5 py-4 border-b border-white/[0.08] flex items-center justify-between">
          <h3 className="text-sm font-semibold text-[#F4F5F7]">
            Recent Telemetry Frames
          </h3>
          <span className="font-mono text-xs text-[#8A94A6]">
            Latest {Math.min(25, history?.records.length ?? 0)} frames
          </span>
        </div>

        {!history?.records.length ? (
          <EmptyState
            title="No telemetry frames loaded"
            description="Historical records will populate here as frames are stored in SQLite."
          />
        ) : (
          <div className="overflow-x-auto max-h-80">
            <table className="w-full text-left border-collapse">
              <thead className="sticky top-0 bg-[#14171D] z-10">
                <tr className="border-b border-white/[0.08] text-[11px] font-mono uppercase tracking-wider text-[#8A94A6]">
                  <th className="py-3 pl-5 pr-3">Timestamp</th>
                  <th className="py-3 px-3">Status</th>
                  <th className="py-3 px-3 text-right">Health</th>
                  <th className="py-3 px-3 text-right">Engine °C</th>
                  <th className="py-3 px-3 text-right">Oil PSI</th>
                  <th className="py-3 pl-3 pr-5 text-right">Battery V</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/[0.05] text-xs font-mono tabular-nums">
                {[...history.records]
                  .sort((a, b) => b.timestamp.localeCompare(a.timestamp))
                  .slice(0, 25)
                  .map((r, idx) => (
                    <tr
                      key={`${r.timestamp}-${idx}`}
                      className="hover:bg-white/[0.025] transition-colors text-[#D1D5DB]"
                    >
                      <td className="py-2.5 pl-5 pr-3 text-[#8A94A6] whitespace-nowrap">
                        {formatTimestamp(r.timestamp)}
                      </td>
                      <td className="py-2.5 px-3 whitespace-nowrap">
                        <StatusBadge status={r.status} />
                      </td>
                      <td className="py-2.5 px-3 text-right font-semibold text-[#F4F5F7]">
                        {r.health_score != null ? r.health_score.toFixed(1) : '—'}
                      </td>
                      <td className="py-2.5 px-3 text-right">
                        {formatNum(r.telemetry.engine?.engine_temp_c)}
                      </td>
                      <td className="py-2.5 px-3 text-right">
                        {formatNum(r.telemetry.engine?.oil_pressure_psi)}
                      </td>
                      <td className="py-2.5 pl-3 pr-5 text-right">
                        {formatNum(r.telemetry.electrical?.battery_voltage, 2)}
                      </td>
                    </tr>
                  ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

/* ============================================================================
 * 3. ALERT CENTER
 * ========================================================================== */

function AlertCenterSection({
  alerts,
  vehicles,
  alertVehicleFilter,
  alertSeverityFilter,
  onSelectVehicle,
  onAlertVehicleFilterChange,
  onAlertSeverityFilterChange,
}: Props) {
  const [lifecycleFilter, setLifecycleFilter] = useState<'ALL' | 'NEW' | 'RESOLVED'>('ALL');

  const counts = useMemo(() => {
    return {
      total: alerts.length,
      newCount: alerts.filter((a) => a.event_type === 'NEW').length,
      resolvedCount: alerts.filter((a) => a.event_type === 'RESOLVED').length,
      criticalCount: alerts.filter((a) => a.severity === 'CRITICAL').length,
    };
  }, [alerts]);

  const filteredAlerts = useMemo(() => {
    return alerts.filter((a) => {
      if (alertVehicleFilter && a.asset_id !== alertVehicleFilter) return false;
      if (alertSeverityFilter && a.severity !== alertSeverityFilter) return false;
      if (lifecycleFilter !== 'ALL' && a.event_type !== lifecycleFilter) return false;
      return true;
    });
  }, [alerts, alertVehicleFilter, alertSeverityFilter, lifecycleFilter]);

  const hasActiveFilters =
    Boolean(alertVehicleFilter) ||
    Boolean(alertSeverityFilter) ||
    lifecycleFilter !== 'ALL';

  const resetFilters = () => {
    onAlertVehicleFilterChange('');
    onAlertSeverityFilterChange('');
    setLifecycleFilter('ALL');
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-2">
        <div>
          <p className="text-[11px] font-mono uppercase tracking-[0.16em] text-[#8A94A6]">
            Incident Lifecycle Log
          </p>
          <h1 className="mt-1 text-2xl sm:text-[26px] font-bold tracking-tight text-[#F4F5F7]">
            Alert Center
          </h1>
        </div>
        <p className="text-xs text-[#8A94A6]">
          Rule-triggered NEW and RESOLVED fault transitions from backend alert history
        </p>
      </div>

      {/* Summary Strip */}
      <section
        aria-label="Alert lifecycle metrics"
        className="surface-panel grid grid-cols-2 lg:grid-cols-4 divide-y lg:divide-y-0 lg:divide-x divide-white/[0.08]"
      >
        <div className="p-5 flex flex-col justify-between">
          <div className="flex items-center justify-between text-xs text-[#8A94A6]">
            <span>New Triggers</span>
            <Clock className="w-4 h-4 text-[#EF4444]" aria-hidden="true" />
          </div>
          <div className="mt-3 font-mono tabular-nums text-2xl sm:text-3xl font-bold text-[#F87171]">
            {counts.newCount}
          </div>
        </div>

        <div className="p-5 flex flex-col justify-between">
          <div className="flex items-center justify-between text-xs text-[#8A94A6]">
            <span>Resolved Events</span>
            <CheckCircle2 className="w-4 h-4 text-[#10B981]" aria-hidden="true" />
          </div>
          <div className="mt-3 font-mono tabular-nums text-2xl sm:text-3xl font-bold text-[#34D399]">
            {counts.resolvedCount}
          </div>
        </div>

        <div className="p-5 flex flex-col justify-between">
          <div className="flex items-center justify-between text-xs text-[#8A94A6]">
            <span>Critical Severity</span>
            <OctagonAlert className="w-4 h-4 text-[#F59E0B]" aria-hidden="true" />
          </div>
          <div className="mt-3 font-mono tabular-nums text-2xl sm:text-3xl font-bold text-[#FBBF24]">
            {counts.criticalCount}
          </div>
        </div>

        <div className="p-5 flex flex-col justify-between">
          <div className="flex items-center justify-between text-xs text-[#8A94A6]">
            <span>Total Recorded</span>
            <Activity className="w-4 h-4 text-[#3B82F6]" aria-hidden="true" />
          </div>
          <div className="mt-3 font-mono tabular-nums text-2xl sm:text-3xl font-bold text-[#F4F5F7]">
            {counts.total}
          </div>
        </div>
      </section>

      {/* Filter Bar */}
      <section
        aria-label="Alert filters"
        className="surface-panel p-4 flex flex-wrap items-center justify-between gap-3"
      >
        <div className="flex flex-wrap items-center gap-2.5">
          {/* Lifecycle Segmented Control */}
          <div
            role="group"
            aria-label="Filter by lifecycle event type"
            className="inline-flex items-center p-1 rounded-xl bg-[#090A0C] border border-white/[0.08]"
          >
            {(['ALL', 'NEW', 'RESOLVED'] as const).map((type) => (
              <button
                key={type}
                type="button"
                onClick={() => setLifecycleFilter(type)}
                className={`px-3 py-1.5 rounded-lg font-mono text-xs transition-all cursor-pointer ${
                  lifecycleFilter === type
                    ? 'bg-[#1A1E26] text-[#F4F5F7] font-semibold border border-white/[0.1]'
                    : 'text-[#8A94A6] hover:text-[#F4F5F7] border border-transparent'
                }`}
              >
                {type === 'ALL' ? 'All Events' : type}
              </button>
            ))}
          </div>

          {/* Severity Segmented Control */}
          <div
            role="group"
            aria-label="Filter by severity"
            className="inline-flex items-center p-1 rounded-xl bg-[#090A0C] border border-white/[0.08]"
          >
            {(
              [
                { id: '', label: 'All Severities' },
                { id: 'CRITICAL', label: 'Critical' },
                { id: 'WARNING', label: 'Warning' },
                { id: 'INFO', label: 'Info' },
              ] as const
            ).map((sev) => (
              <button
                key={sev.label}
                type="button"
                onClick={() => onAlertSeverityFilterChange(sev.id)}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all cursor-pointer ${
                  alertSeverityFilter === sev.id
                    ? 'bg-[#1A1E26] text-[#F4F5F7] border border-white/[0.1]'
                    : 'text-[#8A94A6] hover:text-[#F4F5F7] border border-transparent'
                }`}
              >
                {sev.label}
              </button>
            ))}
          </div>

          {/* Vehicle Filter Select */}
          <select
            aria-label="Filter alerts by vehicle"
            value={alertVehicleFilter}
            onChange={(e) => onAlertVehicleFilterChange(e.target.value)}
            className="rounded-xl border border-white/[0.1] bg-[#090A0C] px-3 py-2 font-mono text-xs text-[#F4F5F7] focus:outline-none focus:border-[#3B82F6] cursor-pointer"
          >
            <option value="">All Vehicles ({vehicles.length})</option>
            {vehicles.map((v) => (
              <option key={v.asset_id} value={v.asset_id}>
                {v.asset_id}
              </option>
            ))}
          </select>

          {hasActiveFilters && (
            <button
              type="button"
              onClick={resetFilters}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-medium text-[#8A94A6] hover:text-[#F4F5F7] bg-white/[0.04] hover:bg-white/[0.08] transition-colors cursor-pointer"
            >
              <RotateCcw className="w-3 h-3" aria-hidden="true" />
              <span>Reset</span>
            </button>
          )}
        </div>

        <span className="font-mono text-xs text-[#8A94A6] tabular-nums">
          Showing {filteredAlerts.length} of {alerts.length}
        </span>
      </section>

      {/* Incident Event Table */}
      <section className="surface-panel overflow-hidden">
        {filteredAlerts.length === 0 ? (
          <EmptyState
            title="No alert events match these filters"
            description="Adjust the lifecycle, severity, or vehicle filters to inspect additional events."
            actionLabel={hasActiveFilters ? 'Reset Filters' : undefined}
            onAction={hasActiveFilters ? resetFilters : undefined}
          />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-white/[0.08] bg-white/[0.02] text-[11px] font-mono uppercase tracking-wider text-[#8A94A6]">
                  <th className="py-3 pl-5 pr-3">Lifecycle</th>
                  <th className="py-3 px-3">Severity</th>
                  <th className="py-3 px-3">Vehicle</th>
                  <th className="py-3 px-3">Rule / Condition</th>
                  <th className="py-3 px-3">Event Message</th>
                  <th className="py-3 pl-3 pr-5 text-right">Timestamp (UTC)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/[0.06] text-xs">
                {filteredAlerts.map((alert) => {
                  const isResolved = alert.event_type === 'RESOLVED';
                  return (
                    <tr
                      key={alert.id}
                      className={`transition-colors hover:bg-white/[0.025] ${
                        isResolved ? 'opacity-70' : ''
                      }`}
                    >
                      <td className="py-3.5 pl-5 pr-3 whitespace-nowrap align-top">
                        <div className="flex items-center gap-2">
                          <LifecycleBadge eventType={alert.event_type} />
                          <span className="font-mono text-[11px] text-[#5A6475]">
                            #{alert.id}
                          </span>
                        </div>
                      </td>
                      <td className="py-3.5 px-3 whitespace-nowrap align-top">
                        <SeverityBadge severity={alert.severity} />
                      </td>
                      <td className="py-3.5 px-3 whitespace-nowrap align-top">
                        <button
                          type="button"
                          onClick={() => onSelectVehicle(alert.asset_id)}
                          className="inline-flex items-center gap-1 font-mono font-semibold text-[#60A5FA] hover:underline cursor-pointer"
                        >
                          <span>{alert.asset_id}</span>
                          <ArrowUpRight className="w-3 h-3" aria-hidden="true" />
                        </button>
                      </td>
                      <td className="py-3.5 px-3 font-mono text-[#D1D5DB] whitespace-nowrap align-top">
                        {formatIssueTitle(alert.issue_id)}
                      </td>
                      <td className="py-3.5 px-3 text-[#9CA3AF] max-w-md align-top leading-relaxed">
                        {alert.message}
                      </td>
                      <td className="py-3.5 pl-3 pr-5 text-right font-mono tabular-nums text-[#8A94A6] whitespace-nowrap align-top">
                        {formatTimestamp(alert.timestamp)}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

/* ============================================================================
 * ROOT ROUTER EXPORT
 * ========================================================================== */

export function LiveDashboard(props: Props) {
  if (props.activeTab === 'explorer') return <VehicleExplorerSection {...props} />;
  if (props.activeTab === 'alerts') return <AlertCenterSection {...props} />;
  return <FleetOverviewSection {...props} />;
}
