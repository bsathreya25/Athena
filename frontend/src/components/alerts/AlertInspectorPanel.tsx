import { ArrowUpRight, CheckCircle2, Clock } from 'lucide-react';
import type { AlertEvent, AlertLifecycleStatus } from '../../types/athena';
import { Panel } from '../common/Panel';
import {
  AlertLifecycleLabel,
  formatDurationMinutes,
  formatUtcShortDateTime,
  SeverityLabel,
} from '../common/StatusIndicator';
import { EmptyState } from '../common/StateViews';

interface AlertInspectorPanelProps {
  alert: AlertEvent | null;
  isSampleData: boolean;
  onInspectVehicle: (vehicleId: string) => void;
  onUpdateStatus: (alertId: string, nextStatus: AlertLifecycleStatus) => void;
}

const STAGE_ORDER = ['Triggered', 'Acknowledged', 'Diagnostic Review', 'Resolved'] as const;

export function AlertInspectorPanel({
  alert,
  isSampleData,
  onInspectVehicle,
  onUpdateStatus,
}: AlertInspectorPanelProps) {
  if (!alert) {
    return (
      <Panel title="Alert Lifecycle Inspector" className="h-full">
        <EmptyState
          title="No alert selected"
          description="Select an alert event from the history table to inspect its complete lifecycle trail and trigger telemetry."
        />
      </Panel>
    );
  }

  const completedStages = new Set(alert.lifecycleSteps.map((s) => s.stage));

  return (
    <Panel
      title="Alert Lifecycle Inspector"
      subtitle={`${alert.alertId} · ${alert.vehicleId}`}
      className="h-full"
      action={
        <button
          type="button"
          onClick={() => onInspectVehicle(alert.vehicleId)}
          className="inline-flex items-center gap-1 px-3.5 py-1.5 text-xs font-medium text-[#3361FF] hover:text-[#2550E6] bg-[#EEF4FF] rounded-full transition-colors whitespace-nowrap cursor-pointer"
        >
          <span>Inspect Vehicle</span>
          <ArrowUpRight className="w-3.5 h-3.5" aria-hidden="true" />
        </button>
      }
    >
      <div className="space-y-4">
        {/* Header Summary */}
        <div className="space-y-2 pb-4 border-b border-[#EEF2F6]">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <SeverityLabel severity={alert.severity} />
            <AlertLifecycleLabel status={alert.lifecycleStatus} />
          </div>
          <h3 className="text-sm font-bold text-[#0D1014] leading-snug">
            {alert.title}
          </h3>
          <p className="text-xs text-[#64748B] leading-relaxed">
            {alert.description}
          </p>
        </div>

        {/* Metadata Key-Value Grid */}
        <dl className="grid grid-cols-2 gap-x-4 gap-y-3 text-xs pb-4 border-b border-[#EEF2F6]">
          <div>
            <dt className="text-[#94A3B8]">Vehicle Asset</dt>
            <dd className="font-mono text-[#0D1014] font-semibold mt-0.5">
              {alert.vehicleId}{' '}
              <span className="font-sans font-normal text-[#64748B]">
                · {alert.unitName}
              </span>
            </dd>
          </div>
          <div>
            <dt className="text-[#94A3B8]">Code / Subsystem</dt>
            <dd className="mt-0.5">
              <span className="font-mono text-[#0D1014] font-semibold">
                {alert.dtcCode}
              </span>
              <span className="text-[#CBD5E1] mx-1.5">·</span>
              <span className="text-[#64748B]">{alert.subsystem}</span>
            </dd>
          </div>
          <div>
            <dt className="text-[#94A3B8]">Trigger Reading</dt>
            <dd className="font-mono tabular-nums text-[#0D1014] font-medium mt-0.5">
              {alert.triggerSensorReading}
            </dd>
          </div>
          <div>
            <dt className="text-[#94A3B8]">Elapsed / Resolution</dt>
            <dd className="font-mono tabular-nums text-[#0D1014] font-medium mt-0.5">
              {formatDurationMinutes(alert.durationMinutes)}
              {alert.resolvedUtc ? ' (Closed)' : ' (Active)'}
            </dd>
          </div>
        </dl>

        {/* Lifecycle Progression Stepper */}
        <div>
          <div className="flex items-center justify-between mb-3">
            <span className="text-xs font-bold text-[#0D1014]">
              Lifecycle Audit Trail
            </span>
            <span className="text-[11px] font-mono tabular-nums text-[#64748B]">
              {alert.lifecycleSteps.length} recorded{' '}
              {alert.lifecycleSteps.length === 1 ? 'event' : 'events'}
            </span>
          </div>

          <div className="grid grid-cols-4 gap-1.5 mb-4" aria-hidden="true">
            {STAGE_ORDER.map((stage) => {
              const reached = completedStages.has(stage);
              const colorClass = !reached
                ? 'bg-[#EEF2F6]'
                : stage === 'Resolved'
                ? 'bg-[#10B981]'
                : stage === 'Triggered'
                ? 'bg-[#EF4444]'
                : 'bg-[#F59E0B]';
              return <div key={stage} className={`h-1.5 rounded-full ${colorClass}`} />;
            })}
          </div>

          <ol className="space-y-3.5">
            {alert.lifecycleSteps.map((step, index) => (
              <li
                key={`${step.stage}-${step.timestampUtc}-${index}`}
                className="relative pl-5 border-l border-[#E2E8F0] pb-1 last:pb-0"
              >
                <span
                  className={`absolute -left-[5px] top-1 w-2.5 h-2.5 rounded-full ring-2 ring-white ${
                    step.stage === 'Resolved'
                      ? 'bg-[#10B981]'
                      : step.stage === 'Triggered'
                      ? 'bg-[#EF4444]'
                      : 'bg-[#F59E0B]'
                  }`}
                  aria-hidden="true"
                />
                <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                  <span className="font-semibold text-[#0D1014]">{step.stage}</span>
                  <span className="font-mono tabular-nums text-[11px] text-[#64748B]">
                    {formatUtcShortDateTime(step.timestampUtc)}
                  </span>
                </div>
                <div className="text-[11px] text-[#94A3B8] mt-0.5">{step.actor}</div>
                <p className="text-xs text-[#475569] mt-1 leading-relaxed">
                  {step.note}
                </p>
              </li>
            ))}
          </ol>
        </div>

        {/* Lifecycle Transition Controls */}
        {alert.lifecycleStatus !== 'resolved' && (
          <div className="pt-4 border-t border-[#EEF2F6] space-y-2.5">
            <div className="flex flex-wrap items-center gap-2.5">
              {alert.lifecycleStatus === 'new' && (
                <button
                  type="button"
                  onClick={() => onUpdateStatus(alert.alertId, 'acknowledged')}
                  className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-medium text-white bg-[#0D1014] hover:bg-[#1E242E] rounded-full transition-colors whitespace-nowrap cursor-pointer"
                >
                  <Clock className="w-3.5 h-3.5 text-[#FBBF24]" aria-hidden="true" />
                  <span>Acknowledge Alert</span>
                </button>
              )}
              <button
                type="button"
                onClick={() => onUpdateStatus(alert.alertId, 'resolved')}
                className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-medium text-[#0D1014] bg-[#F4F6FA] hover:bg-[#E8ECF2] border border-[#E8ECF2] rounded-full transition-colors whitespace-nowrap cursor-pointer"
              >
                <CheckCircle2 className="w-3.5 h-3.5 text-[#059669]" aria-hidden="true" />
                <span>Mark Resolved</span>
              </button>
            </div>
            {isSampleData && (
              <p className="text-[11px] text-[#94A3B8]">
                Prototype mode: updates preview UI state and dispatch PATCH
                /api/v1/alerts/:id once Athena&apos;s Python API is bound.
              </p>
            )}
          </div>
        )}
      </div>
    </Panel>
  );
}
