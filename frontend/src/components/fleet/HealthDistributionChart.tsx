import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type { HealthDistributionBucket, HealthStatus } from '../../types/athena';
import { Panel } from '../common/Panel';

interface HealthDistributionChartProps {
  buckets: HealthDistributionBucket[];
  totalVehicles: number;
  healthyCount: number;
  warningCount: number;
  criticalCount: number;
}

const BUCKET_COLORS: Record<string, string> = {
  Critical: '#EF4444',
  Warning: '#F59E0B',
  Healthy: '#3361FF',
  Optimal: '#10B981',
};

function DistributionTooltip({
  active,
  payload,
}: {
  active?: boolean;
  payload?: { payload: HealthDistributionBucket }[];
}) {
  if (!active || !payload?.length) return null;
  const item = payload[0].payload;
  return (
    <div className="bg-[#171C24] border border-[#2A3241] rounded-xl px-3.5 py-2.5 text-xs shadow-xl">
      <div className="font-semibold text-white">
        {item.bucket} ({item.range})
      </div>
      <div className="mt-1.5 flex items-center justify-between gap-5 font-mono tabular-nums text-[#8B9BB4]">
        <span>Vehicles</span>
        <span className="text-white font-medium">{item.count}</span>
      </div>
      <div className="mt-0.5 flex items-center justify-between gap-5 font-mono tabular-nums text-[#8B9BB4]">
        <span>Fleet Share</span>
        <span className="text-white font-medium">{item.percentage.toFixed(1)}%</span>
      </div>
    </div>
  );
}

export function HealthDistributionChart({
  buckets,
  totalVehicles,
  healthyCount,
  warningCount,
  criticalCount,
}: HealthDistributionChartProps) {
  const safeTotal = totalVehicles || 1;
  const healthyPct = (healthyCount / safeTotal) * 100;
  const warningPct = (warningCount / safeTotal) * 100;
  const criticalPct = (criticalCount / safeTotal) * 100;

  const statusRows: { label: string; status: HealthStatus; count: number; pct: number; color: string }[] = [
    { label: 'Healthy (80–100)', status: 'healthy', count: healthyCount, pct: healthyPct, color: 'bg-[#10B981]' },
    { label: 'Warning (60–79)', status: 'warning', count: warningCount, pct: warningPct, color: 'bg-[#F59E0B]' },
    { label: 'Critical (<60)', status: 'critical', count: criticalCount, pct: criticalPct, color: 'bg-[#EF4444]' },
  ];

  return (
    <Panel
      variant="obsidian"
      title="Fleet Health Distribution"
      subtitle="Score bands · Backend health distribution"
      className="h-full"
      action={
        <span className="font-mono tabular-nums text-xs text-[#34D399]">
          {totalVehicles} units
        </span>
      }
    >
      <div className="flex flex-col h-full justify-between gap-5">
        {/* Stacked composition bar */}
        <div>
          <div className="h-2.5 w-full bg-[#1C222C] rounded-full overflow-hidden flex gap-0.5 p-0.5">
            <div
              className="bg-[#10B981] h-full rounded-full"
              style={{ width: `${healthyPct}%` }}
              title={`Healthy: ${healthyCount}`}
            />
            <div
              className="bg-[#F59E0B] h-full rounded-full"
              style={{ width: `${warningPct}%` }}
              title={`Warning: ${warningCount}`}
            />
            <div
              className="bg-[#EF4444] h-full rounded-full"
              style={{ width: `${criticalPct}%` }}
              title={`Critical: ${criticalCount}`}
            />
          </div>
        </div>

        {/* Recharts bar chart on obsidian surface */}
        <div className="h-48 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={buckets}
              margin={{ top: 8, right: 8, left: -24, bottom: 0 }}
              barCategoryGap="24%"
            >
              <CartesianGrid
                strokeDasharray="3 4"
                vertical={false}
                stroke="#1E242E"
              />
              <XAxis
                dataKey="bucket"
                tick={{ fill: '#8B9BB4', fontSize: 11, fontFamily: 'Public Sans, sans-serif' }}
                axisLine={{ stroke: '#1E242E' }}
                tickLine={false}
              />
              <YAxis
                allowDecimals={false}
                tick={{ fill: '#64748B', fontSize: 11, fontFamily: 'IBM Plex Mono, monospace' }}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                cursor={{ fill: '#171C24', opacity: 0.7 }}
                content={<DistributionTooltip />}
              />
              <Bar dataKey="count" radius={[8, 8, 2, 2]} maxBarSize={44} isAnimationActive={false}>
                {buckets.map((entry) => (
                  <Cell
                    key={entry.bucket}
                    fill={BUCKET_COLORS[entry.bucket] ?? '#3361FF'}
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Crisp breakdown footer */}
        <div className="border-t border-[#1E242E] pt-3.5 divide-y divide-[#1E242E]">
          {statusRows.map((row) => (
            <div
              key={row.status}
              className="py-2 flex items-center justify-between text-xs"
            >
              <span className="flex items-center gap-2.5 text-[#94A3B8]">
                <span className={`w-2 h-2 rounded-full shrink-0 ${row.color}`} aria-hidden="true" />
                <span>{row.label}</span>
              </span>
              <span className="font-mono tabular-nums text-white">
                {row.count}{' '}
                <span className="text-[#64748B]">({row.pct.toFixed(1)}%)</span>
              </span>
            </div>
          ))}
        </div>
      </div>
    </Panel>
  );
}
