import { useMemo, useState } from 'react';
import { ArrowUpRight } from 'lucide-react';
import type { ActiveFault, Severity } from '../../types/athena';
import { Panel } from '../common/Panel';
import { formatUtcShortDateTime, SeverityLabel } from '../common/StatusIndicator';
import { EmptyState } from '../common/StateViews';

interface ActiveFaultRegisterProps {
  faults: ActiveFault[];
  onInspectVehicle: (vehicleId: string) => void;
  onOpenAlertsForVehicle: (vehicleId: string) => void;
}

export function ActiveFaultRegister({
  faults,
  onInspectVehicle,
  onOpenAlertsForVehicle,
}: ActiveFaultRegisterProps) {
  const [severityFilter, setSeverityFilter] = useState<'all' | Severity>('all');

  const visibleFaults = useMemo(() => {
    if (severityFilter === 'all') return faults;
    return faults.filter((f) => f.severity === severityFilter);
  }, [faults, severityFilter]);

  return (
    <Panel
      title="Active Fault Register"
      subtitle={`${visibleFaults.length} open diagnostic faults across active units`}
      noPadding
      action={
        <div
          className="inline-flex items-center p-1 bg-[#F4F6FA] border border-[#E8ECF2] rounded-xl"
          role="group"
          aria-label="Filter active faults by severity"
        >
          {(['all', 'critical', 'warning'] as const).map((sev) => (
            <button
              key={sev}
              type="button"
              onClick={() => setSeverityFilter(sev)}
              className={`px-3 py-1 text-xs font-medium rounded-lg transition-all whitespace-nowrap cursor-pointer ${
                severityFilter === sev
                  ? 'bg-white text-[#0D1014] shadow-xs'
                  : 'text-[#64748B] hover:text-[#0D1014]'
              }`}
            >
              {sev === 'all' ? 'All' : sev === 'critical' ? 'Critical' : 'Warning'}
            </button>
          ))}
        </div>
      }
    >
      {visibleFaults.length === 0 ? (
        <EmptyState
          title="No active faults in selected severity"
          description="All vehicles in this severity category are operating without latched faults."
          actionLabel={severityFilter !== 'all' ? 'Show All Faults' : undefined}
          onAction={severityFilter !== 'all' ? () => setSeverityFilter('all') : undefined}
        />
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-[#EEF2F6] bg-[#F8FAFC] text-xs font-medium text-[#64748B]">
                <th className="py-3 pl-6 pr-3 whitespace-nowrap">Fault ID</th>
                <th className="py-3 px-3 whitespace-nowrap">Vehicle</th>
                <th className="py-3 px-3 whitespace-nowrap">Severity</th>
                <th className="py-3 px-3 whitespace-nowrap">Code / Subsystem</th>
                <th className="py-3 px-3">Fault Summary</th>
                <th className="py-3 px-3 whitespace-nowrap">Detected</th>
                <th className="py-3 pl-3 pr-6 text-right whitespace-nowrap">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#EEF2F6] text-xs">
              {visibleFaults.map((fault) => (
                <tr
                  key={fault.faultId}
                  className="hover:bg-[#F8FAFC] transition-colors duration-150"
                >
                  <td className="py-3 pl-6 pr-3 font-mono tabular-nums text-[#64748B] whitespace-nowrap">
                    {fault.faultId}
                  </td>
                  <td className="py-3 px-3 whitespace-nowrap">
                    <button
                      type="button"
                      onClick={() => onInspectVehicle(fault.vehicleId)}
                      className="font-mono font-semibold text-[#3361FF] hover:underline cursor-pointer"
                    >
                      {fault.vehicleId}
                    </button>
                  </td>
                  <td className="py-3 px-3 whitespace-nowrap">
                    <SeverityLabel severity={fault.severity} />
                  </td>
                  <td className="py-3 px-3 whitespace-nowrap">
                    <span className="font-mono font-semibold text-[#0D1014]">
                      {fault.dtcCode}
                    </span>
                    <span className="text-[#CBD5E1] mx-1.5" aria-hidden="true">
                      ·
                    </span>
                    <span className="text-[#64748B]">{fault.subsystem}</span>
                  </td>
                  <td className="py-3 px-3 text-[#0D1014] max-w-md">
                    <span className="line-clamp-1">{fault.summary}</span>
                  </td>
                  <td className="py-3 px-3 font-mono tabular-nums text-[#64748B] whitespace-nowrap">
                    {formatUtcShortDateTime(fault.detectedUtc)}
                  </td>
                  <td className="py-3 pl-3 pr-6 text-right whitespace-nowrap">
                    <div className="inline-flex items-center gap-3.5">
                      <button
                        type="button"
                        onClick={() => onInspectVehicle(fault.vehicleId)}
                        className="text-xs font-medium text-[#64748B] hover:text-[#0D1014] transition-colors cursor-pointer"
                      >
                        Telemetry
                      </button>
                      <button
                        type="button"
                        onClick={() => onOpenAlertsForVehicle(fault.vehicleId)}
                        className="inline-flex items-center gap-1 text-xs font-medium text-[#3361FF] hover:text-[#2550E6] transition-colors cursor-pointer"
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
    </Panel>
  );
}
