import { useMemo, useState } from 'react';
import { ArrowUpDown, ChevronRight } from 'lucide-react';
import type { VehicleRecord } from '../../types/athena';
import { Panel } from '../common/Panel';
import {
  healthBarColor,
  healthScoreTextColor,
  HealthStatusLabel,
} from '../common/StatusIndicator';

interface VehicleRankingPanelProps {
  vehicles: VehicleRecord[];
  onSelectVehicle: (vehicleId: string) => void;
}

export function VehicleRankingPanel({
  vehicles,
  onSelectVehicle,
}: VehicleRankingPanelProps) {
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('asc');

  const rankedVehicles = useMemo(() => {
    return [...vehicles].sort((a, b) =>
      sortOrder === 'asc'
        ? a.healthScore - b.healthScore
        : b.healthScore - a.healthScore
    );
  }, [vehicles, sortOrder]);

  return (
    <Panel
      title="Vehicle Health Ranking"
      subtitle="Ordered by backend health score · Select a unit to open Vehicle Explorer"
      noPadding
      className="h-full"
      action={
        <button
          type="button"
          onClick={() => setSortOrder((prev) => (prev === 'asc' ? 'desc' : 'asc'))}
          className="inline-flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-medium text-[#0D1014] bg-[#F4F6FA] hover:bg-[#E8ECF2] border border-[#E8ECF2] rounded-full transition-colors whitespace-nowrap cursor-pointer"
        >
          <ArrowUpDown className="w-3.5 h-3.5 text-[#3361FF]" aria-hidden="true" />
          <span>{sortOrder === 'asc' ? 'Lowest First' : 'Highest First'}</span>
        </button>
      }
    >
      <div className="max-h-[372px] overflow-y-auto divide-y divide-[#EEF2F6]">
        {rankedVehicles.map((vehicle, idx) => (
          <button
            key={vehicle.vehicleId}
            type="button"
            onClick={() => onSelectVehicle(vehicle.vehicleId)}
            className="w-full px-6 py-3 flex items-center gap-3.5 text-left hover:bg-[#F8FAFC] transition-colors duration-150 cursor-pointer group focus-visible:outline-none focus-visible:bg-[#F4F6FA]"
          >
            <span className="w-6 font-mono tabular-nums text-xs text-[#94A3B8] shrink-0">
              {String(idx + 1).padStart(2, '0')}
            </span>

            <div className="min-w-0 w-40 sm:w-48 shrink-0">
              <div className="flex items-center gap-2">
                <span className="font-mono text-xs font-semibold text-[#0D1014] group-hover:text-[#3361FF] transition-colors">
                  {vehicle.vehicleId}
                </span>
                <span className="text-xs text-[#94A3B8] truncate">
                  {vehicle.region}
                </span>
              </div>
              <div className="text-xs text-[#64748B] truncate mt-0.5">
                {vehicle.unitName}
              </div>
            </div>

            <div className="flex-1 min-w-[70px] hidden sm:block">
              <div className="h-2 w-full bg-[#EEF2F6] rounded-full overflow-hidden">
                <div
                  className={`h-full rounded-full ${healthBarColor(vehicle.healthStatus)}`}
                  style={{ width: `${vehicle.healthScore}%` }}
                />
              </div>
            </div>

            <div className="w-20 hidden md:flex justify-end shrink-0">
              <HealthStatusLabel status={vehicle.healthStatus} />
            </div>

            <div className="w-14 text-right font-mono tabular-nums text-xs font-semibold shrink-0">
              <span className={healthScoreTextColor(vehicle.healthStatus)}>
                {vehicle.healthScore}
              </span>
              <span className="text-[#94A3B8] font-normal">/100</span>
            </div>

            <ChevronRight
              className="w-4 h-4 text-[#CBD5E1] group-hover:text-[#0D1014] shrink-0 transition-colors"
              aria-hidden="true"
            />
          </button>
        ))}
      </div>
    </Panel>
  );
}
