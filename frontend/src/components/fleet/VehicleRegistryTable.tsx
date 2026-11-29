import { useMemo, useState } from 'react';
import { ArrowUpDown, ChevronRight, Search } from 'lucide-react';
import type { HealthStatus, VehicleRecord } from '../../types/athena';
import { Panel } from '../common/Panel';
import {
  formatUtcTime,
  healthScoreTextColor,
  HealthStatusLabel,
} from '../common/StatusIndicator';
import { EmptyState } from '../common/StateViews';

interface VehicleRegistryTableProps {
  vehicles: VehicleRecord[];
  onSelectVehicle: (vehicleId: string) => void;
}

type StatusFilter = 'all' | HealthStatus;
type SortColumn =
  | 'vehicleId'
  | 'healthScore'
  | 'engineTempC'
  | 'oilPressureKpa'
  | 'activeFaultCount';

export function VehicleRegistryTable({
  vehicles,
  onSelectVehicle,
}: VehicleRegistryTableProps) {
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<StatusFilter>('all');
  const [sortCol, setSortCol] = useState<SortColumn>('healthScore');
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('asc');

  const handleSort = (col: SortColumn) => {
    if (sortCol === col) {
      setSortDir((prev) => (prev === 'asc' ? 'desc' : 'asc'));
    } else {
      setSortCol(col);
      setSortDir('asc');
    }
  };

  const filteredVehicles = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return vehicles
      .filter((v) => {
        if (statusFilter !== 'all' && v.healthStatus !== statusFilter) return false;
        if (!q) return true;
        return (
          v.vehicleId.toLowerCase().includes(q) ||
          v.unitName.toLowerCase().includes(q) ||
          v.region.toLowerCase().includes(q) ||
          v.assignedRoute.toLowerCase().includes(q) ||
          v.vin.toLowerCase().includes(q)
        );
      })
      .sort((a, b) => {
        const multiplier = sortDir === 'asc' ? 1 : -1;
        switch (sortCol) {
          case 'vehicleId':
            return a.vehicleId.localeCompare(b.vehicleId) * multiplier;
          case 'healthScore':
            return (a.healthScore - b.healthScore) * multiplier;
          case 'engineTempC':
            return (
              (a.latestSensors.engineTempC - b.latestSensors.engineTempC) * multiplier
            );
          case 'oilPressureKpa':
            return (
              (a.latestSensors.oilPressureKpa - b.latestSensors.oilPressureKpa) *
              multiplier
            );
          case 'activeFaultCount':
            return (a.activeFaultCount - b.activeFaultCount) * multiplier;
          default:
            return 0;
        }
      });
  }, [vehicles, searchQuery, statusFilter, sortCol, sortDir]);

  const filterButtons: { id: StatusFilter; label: string }[] = [
    { id: 'all', label: 'All Units' },
    { id: 'critical', label: 'Critical' },
    { id: 'warning', label: 'Warning' },
    { id: 'healthy', label: 'Healthy' },
  ];

  return (
    <Panel
      title="Vehicle Registry"
      subtitle={`${filteredVehicles.length} of ${vehicles.length} assets · Click any row to inspect live telemetry`}
      noPadding
      action={
        <div className="flex flex-wrap items-center gap-2.5">
          <div className="relative">
            <Search
              className="w-3.5 h-3.5 text-[#94A3B8] absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none"
              aria-hidden="true"
            />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search ID, route, VIN..."
              aria-label="Search vehicle registry"
              className="w-48 sm:w-56 pl-8 pr-3.5 py-1.5 text-xs bg-[#F4F6FA] border border-[#E8ECF2] rounded-full text-[#0D1014] placeholder-[#94A3B8] focus:outline-none focus:bg-white focus:border-[#3361FF]"
            />
          </div>
          <div
            className="inline-flex items-center p-1 bg-[#F4F6FA] border border-[#E8ECF2] rounded-xl"
            role="group"
            aria-label="Filter registry by health status"
          >
            {filterButtons.map((btn) => (
              <button
                key={btn.id}
                type="button"
                onClick={() => setStatusFilter(btn.id)}
                className={`px-3 py-1 text-xs font-medium rounded-lg transition-all whitespace-nowrap cursor-pointer ${
                  statusFilter === btn.id
                    ? 'bg-white text-[#0D1014] shadow-xs'
                    : 'text-[#64748B] hover:text-[#0D1014]'
                }`}
              >
                {btn.label}
              </button>
            ))}
          </div>
        </div>
      }
    >
      {filteredVehicles.length === 0 ? (
        <EmptyState
          title="No vehicles match the active filter"
          description="Adjust the status filter or search query to inspect the complete fleet registry."
          actionLabel="Clear Filters"
          onAction={() => {
            setSearchQuery('');
            setStatusFilter('all');
          }}
        />
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-[#EEF2F6] bg-[#F8FAFC] text-xs font-medium text-[#64748B]">
                <th className="py-3 pl-6 pr-3 whitespace-nowrap">
                  <button
                    type="button"
                    onClick={() => handleSort('vehicleId')}
                    className="inline-flex items-center gap-1 hover:text-[#0D1014] cursor-pointer"
                  >
                    <span>Vehicle ID</span>
                    <ArrowUpDown className="w-3 h-3 text-[#94A3B8]" aria-hidden="true" />
                  </button>
                </th>
                <th className="py-3 px-3 whitespace-nowrap">Model & Class</th>
                <th className="py-3 px-3 whitespace-nowrap">Corridor / Route</th>
                <th className="py-3 px-3 whitespace-nowrap">Status</th>
                <th className="py-3 px-3 text-right whitespace-nowrap">
                  <button
                    type="button"
                    onClick={() => handleSort('healthScore')}
                    className="inline-flex items-center gap-1 hover:text-[#0D1014] cursor-pointer"
                  >
                    <span>Health</span>
                    <ArrowUpDown className="w-3 h-3 text-[#94A3B8]" aria-hidden="true" />
                  </button>
                </th>
                <th className="py-3 px-3 text-right whitespace-nowrap">
                  <button
                    type="button"
                    onClick={() => handleSort('engineTempC')}
                    className="inline-flex items-center gap-1 hover:text-[#0D1014] cursor-pointer"
                  >
                    <span>Engine Temp</span>
                    <ArrowUpDown className="w-3 h-3 text-[#94A3B8]" aria-hidden="true" />
                  </button>
                </th>
                <th className="py-3 px-3 text-right whitespace-nowrap">
                  <button
                    type="button"
                    onClick={() => handleSort('oilPressureKpa')}
                    className="inline-flex items-center gap-1 hover:text-[#0D1014] cursor-pointer"
                  >
                    <span>Oil Press.</span>
                    <ArrowUpDown className="w-3 h-3 text-[#94A3B8]" aria-hidden="true" />
                  </button>
                </th>
                <th className="py-3 px-3 text-right whitespace-nowrap">
                  <button
                    type="button"
                    onClick={() => handleSort('activeFaultCount')}
                    className="inline-flex items-center gap-1 hover:text-[#0D1014] cursor-pointer"
                  >
                    <span>Faults</span>
                    <ArrowUpDown className="w-3 h-3 text-[#94A3B8]" aria-hidden="true" />
                  </button>
                </th>
                <th className="py-3 pl-3 pr-6 text-right whitespace-nowrap">Last Frame</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#EEF2F6] text-xs">
              {filteredVehicles.map((v) => (
                <tr
                  key={v.vehicleId}
                  onClick={() => onSelectVehicle(v.vehicleId)}
                  tabIndex={0}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                      e.preventDefault();
                      onSelectVehicle(v.vehicleId);
                    }
                  }}
                  className="hover:bg-[#F8FAFC] transition-colors duration-150 cursor-pointer group focus-visible:outline-none focus-visible:bg-[#F4F6FA]"
                >
                  <td className="py-3 pl-6 pr-3 whitespace-nowrap">
                    <div className="font-mono font-semibold text-[#0D1014] group-hover:text-[#3361FF] transition-colors">
                      {v.vehicleId}
                    </div>
                    <div className="text-[11px] text-[#94A3B8]">{v.operatingState}</div>
                  </td>
                  <td className="py-3 px-3 whitespace-nowrap">
                    <div className="text-[#0D1014] font-medium">{v.unitName}</div>
                    <div className="text-[11px] text-[#64748B]">{v.vehicleClass}</div>
                  </td>
                  <td className="py-3 px-3 whitespace-nowrap">
                    <div className="text-[#0D1014]">{v.region}</div>
                    <div className="text-[11px] text-[#64748B] max-w-[200px] truncate">
                      {v.assignedRoute}
                    </div>
                  </td>
                  <td className="py-3 px-3 whitespace-nowrap">
                    <HealthStatusLabel status={v.healthStatus} />
                  </td>
                  <td className="py-3 px-3 text-right font-mono tabular-nums whitespace-nowrap">
                    <span className={`font-semibold ${healthScoreTextColor(v.healthStatus)}`}>
                      {v.healthScore}
                    </span>
                    <span className="text-[#94A3B8]">/100</span>
                  </td>
                  <td className="py-3 px-3 text-right font-mono tabular-nums whitespace-nowrap">
                    <span
                      className={
                        v.latestSensors.engineTempC >= 105
                          ? 'text-[#DC2626] font-semibold'
                          : v.latestSensors.engineTempC >= 97
                          ? 'text-[#D97706] font-medium'
                          : 'text-[#0D1014]'
                      }
                    >
                      {v.latestSensors.engineTempC.toFixed(1)} °C
                    </span>
                  </td>
                  <td className="py-3 px-3 text-right font-mono tabular-nums whitespace-nowrap">
                    <span
                      className={
                        v.latestSensors.oilPressureKpa < 210
                          ? 'text-[#DC2626] font-semibold'
                          : v.latestSensors.oilPressureKpa < 280
                          ? 'text-[#D97706] font-medium'
                          : 'text-[#0D1014]'
                      }
                    >
                      {v.latestSensors.oilPressureKpa} kPa
                    </span>
                  </td>
                  <td className="py-3 px-3 text-right font-mono tabular-nums whitespace-nowrap">
                    <span
                      className={
                        v.activeFaultCount > 0 ? 'text-[#0D1014] font-semibold' : 'text-[#94A3B8]'
                      }
                    >
                      {v.activeFaultCount}
                    </span>
                  </td>
                  <td className="py-3 pl-3 pr-6 text-right font-mono tabular-nums text-[#64748B] whitespace-nowrap">
                    <span className="inline-flex items-center justify-end gap-1.5">
                      <span>{formatUtcTime(v.lastTelemetryUtc)}</span>
                      <ChevronRight
                        className="w-3.5 h-3.5 text-[#CBD5E1] group-hover:text-[#0D1014]"
                        aria-hidden="true"
                      />
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </Panel>
  );
}
