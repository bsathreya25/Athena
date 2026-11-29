import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { ArrowRight } from 'lucide-react';
import type {
  AlertLifecycleStatus,
  AlertVolumeBucket,
} from '../../types/athena';
import { Panel } from '../common/Panel';
import { formatDurationMinutes } from '../common/StatusIndicator';

interface AlertLifecycleChartsProps {
  volumeTimeline: AlertVolumeBucket[];
  newCount: number;
  acknowledgedCount: number;
  resolvedCount: number;
  medianResolutionMinutes: number;
  activeLifecycleFilter: 'all' | AlertLifecycleStatus;
  onSelectLifecycleFilter: (status: 'all' | AlertLifecycleStatus) => void;
}

function VolumeTooltip({
  active,
  payload,
  label,
}: {
  active?: boolean;
  payload?: { name: string; value: number; color: string }[];
  label?: string;
}) {
  if (!active || !payload?.length) return null;
  return (
    <div className="bg-[#0E1116] border border-[#252D3A] rounded-xl px-3.5 py-2.5 text-xs shadow-xl">
      <div className="font-mono text-[#8B9BB4] pb-1.5 mb-1.5 border-b border-[#1E242E]">
        Window {label} UTC
      </div>
      <div className="space-y-1 font-mono tabular-nums">
        {payload.map((item) => (
          <div key={item.name} className="flex items-center justify-between gap-4">
            <span className="flex items-center gap-2 text-[#94A3B8] font-sans">
              <span
                className="w-2 h-2 rounded-full shrink-0"
                style={{ backgroundColor: item.color }}
              />
              <span>{item.name}</span>
            </span>
            <span className="text-white font-semibold">{item.value}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export function AlertLifecycleCharts({
  volumeTimeline,
  newCount,
  acknowledgedCount,
  resolvedCount,
  medianResolutionMinutes,
  activeLifecycleFilter,
  onSelectLifecycleFilter,
}: AlertLifecycleChartsProps) {
  const total = newCount + acknowledgedCount + resolvedCount || 1;
  const resolutionRate = (resolvedCount / total) * 100;

  const stages: {
    id: AlertLifecycleStatus;
    label: string;
    description: string;
    count: number;
    pct: number;
    barClass: string;
    textClass: string;
  }[] = [
    {
      id: 'new',
      label: '01 · Triggered (New)',
      description: 'Awaiting operator triage',
      count: newCount,
      pct: (newCount / total) * 100,
      barClass: 'bg-[#EF4444]',
      textClass: 'text-[#F87171]',
    },
    {
      id: 'acknowledged',
      label: '02 · Acknowledged',
      description: 'Assigned to dispatch or service bay',
      count: acknowledgedCount,
      pct: (acknowledgedCount / total) * 100,
      barClass: 'bg-[#F59E0B]',
      textClass: 'text-[#FBBF24]',
    },
    {
      id: 'resolved',
      label: '03 · Resolved',
      description: 'Fault cleared and verified',
      count: resolvedCount,
      pct: (resolvedCount / total) * 100,
      barClass: 'bg-[#10B981]',
      textClass: 'text-[#34D399]',
    },
  ];

  return (
    <div className="grid grid-cols-1 xl:grid-cols-12 gap-5 items-stretch">
      <div className="xl:col-span-7 min-w-0">
        <Panel
          title="Alert Ingress & Resolution Flow"
          subtitle="New alerts triggered vs. resolved events per 4-hour interval (UTC)"
          className="h-full"
          action={
            <div className="flex items-center gap-4 text-xs text-[#64748B]">
              <span className="inline-flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-[#3361FF]" aria-hidden="true" />
                <span>New</span>
              </span>
              <span className="inline-flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-[#10B981]" aria-hidden="true" />
                <span>Resolved</span>
              </span>
            </div>
          }
        >
          <div className="h-60 w-full mt-1">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={volumeTimeline}
                margin={{ top: 8, right: 8, left: -22, bottom: 0 }}
                barGap={6}
              >
                <CartesianGrid strokeDasharray="3 5" vertical={false} stroke="#E2E8F0" />
                <XAxis
                  dataKey="period"
                  tick={{ fill: '#64748B', fontSize: 12, fontFamily: 'IBM Plex Mono, monospace' }}
                  axisLine={false}
                  tickLine={false}
                  dy={6}
                />
                <YAxis
                  allowDecimals={false}
                  tick={{ fill: '#64748B', fontSize: 12, fontFamily: 'IBM Plex Mono, monospace' }}
                  axisLine={false}
                  tickLine={false}
                />
                <Tooltip
                  cursor={{ fill: '#F4F6FA', opacity: 0.9 }}
                  content={<VolumeTooltip />}
                />
                <Bar
                  dataKey="newAlerts"
                  name="New Alerts"
                  fill="#3361FF"
                  radius={[7, 7, 2, 2]}
                  maxBarSize={26}
                  isAnimationActive={false}
                />
                <Bar
                  dataKey="resolvedAlerts"
                  name="Resolved Alerts"
                  fill="#10B981"
                  radius={[7, 7, 2, 2]}
                  maxBarSize={26}
                  isAnimationActive={false}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Panel>
      </div>

      <div className="xl:col-span-5 min-w-0">
        <Panel
          variant="obsidian"
          title="Alert Lifecycle Pipeline"
          subtitle="Select a stage to filter alert history"
          className="h-full"
        >
          <div className="flex flex-col justify-between h-full gap-4">
            <div className="flex items-center justify-between text-[11px] font-mono pb-2.5 border-b border-[#1E242E]">
              <span className="text-[#F87171]">Triggered</span>
              <ArrowRight className="w-3.5 h-3.5 text-[#475569]" aria-hidden="true" />
              <span className="text-[#FBBF24]">Acknowledged</span>
              <ArrowRight className="w-3.5 h-3.5 text-[#475569]" aria-hidden="true" />
              <span className="text-[#34D399]">Resolved</span>
            </div>

            <div className="space-y-2.5">
              {stages.map((stage) => {
                const isSelected = activeLifecycleFilter === stage.id;
                return (
                  <button
                    key={stage.id}
                    type="button"
                    onClick={() =>
                      onSelectLifecycleFilter(isSelected ? 'all' : stage.id)
                    }
                    className={`w-full text-left p-3 rounded-2xl border transition-all cursor-pointer ${
                      isSelected
                        ? 'bg-[#171E28] border-[#3361FF]'
                        : 'bg-[#141921] border-[#1E242E] hover:border-[#2C3545]'
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2 text-xs">
                      <span className="font-semibold text-white">{stage.label}</span>
                      <span className="font-mono tabular-nums">
                        <span className={`font-semibold ${stage.textClass}`}>
                          {stage.count}
                        </span>
                        <span className="text-[#64748B]">
                          {' '}
                          ({stage.pct.toFixed(0)}%)
                        </span>
                      </span>
                    </div>
                    <div className="mt-2 h-1.5 w-full bg-[#1E242E] rounded-full overflow-hidden">
                      <div
                        className={`h-full rounded-full ${stage.barClass}`}
                        style={{ width: `${stage.pct}%` }}
                      />
                    </div>
                    <div className="mt-1.5 text-[11px] text-[#8B9BB4]">
                      {stage.description}
                    </div>
                  </button>
                );
              })}
            </div>

            <div className="pt-2.5 border-t border-[#1E242E] flex items-center justify-between text-xs">
              <span className="text-[#8B9BB4]">
                Closure Rate:{' '}
                <span className="font-mono tabular-nums text-[#34D399] font-semibold">
                  {resolutionRate.toFixed(1)}%
                </span>
              </span>
              <span className="text-[#8B9BB4]">
                Median MTTR:{' '}
                <span className="font-mono tabular-nums text-white font-semibold">
                  {formatDurationMinutes(medianResolutionMinutes)}
                </span>
              </span>
            </div>
          </div>
        </Panel>
      </div>
    </div>
  );
}
