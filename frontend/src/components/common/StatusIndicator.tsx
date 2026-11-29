import {
  AlertTriangle,
  CheckCircle2,
  Clock,
  Info,
  OctagonAlert,
} from 'lucide-react';
import type { AlertLifecycleStatus, HealthStatus, Severity } from '../../types/athena';

export function HealthStatusLabel({
  status,
  surface = 'light',
}: {
  status: HealthStatus;
  compact?: boolean;
  surface?: 'light' | 'dark';
}) {
  if (status === 'critical') {
    return (
      <span
        className={`inline-flex items-center gap-1.5 text-xs font-medium whitespace-nowrap ${
          surface === 'dark' ? 'text-[#F87171]' : 'text-[#DC2626]'
        }`}
      >
        <OctagonAlert className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
        <span>Critical</span>
      </span>
    );
  }
  if (status === 'warning') {
    return (
      <span
        className={`inline-flex items-center gap-1.5 text-xs font-medium whitespace-nowrap ${
          surface === 'dark' ? 'text-[#FBBF24]' : 'text-[#D97706]'
        }`}
      >
        <AlertTriangle className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
        <span>Warning</span>
      </span>
    );
  }
  return (
    <span
      className={`inline-flex items-center gap-1.5 text-xs font-medium whitespace-nowrap ${
        surface === 'dark' ? 'text-[#34D399]' : 'text-[#059669]'
      }`}
    >
      <CheckCircle2 className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
      <span>Healthy</span>
    </span>
  );
}

export function SeverityLabel({
  severity,
  surface = 'light',
}: {
  severity: Severity;
  surface?: 'light' | 'dark';
}) {
  if (severity === 'critical') {
    return (
      <span
        className={`inline-flex items-center gap-1.5 text-xs font-medium whitespace-nowrap ${
          surface === 'dark' ? 'text-[#F87171]' : 'text-[#DC2626]'
        }`}
      >
        <OctagonAlert className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
        <span>Critical</span>
      </span>
    );
  }
  if (severity === 'warning') {
    return (
      <span
        className={`inline-flex items-center gap-1.5 text-xs font-medium whitespace-nowrap ${
          surface === 'dark' ? 'text-[#FBBF24]' : 'text-[#D97706]'
        }`}
      >
        <AlertTriangle className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
        <span>Warning</span>
      </span>
    );
  }
  return (
    <span
      className={`inline-flex items-center gap-1.5 text-xs font-medium whitespace-nowrap ${
        surface === 'dark' ? 'text-[#60A5FA]' : 'text-[#3361FF]'
      }`}
    >
      <Info className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
      <span>Advisory</span>
    </span>
  );
}

export function AlertLifecycleLabel({
  status,
  surface = 'light',
}: {
  status: AlertLifecycleStatus;
  surface?: 'light' | 'dark';
}) {
  if (status === 'new') {
    return (
      <span
        className={`inline-flex items-center gap-1.5 text-xs font-medium whitespace-nowrap ${
          surface === 'dark' ? 'text-[#F87171]' : 'text-[#DC2626]'
        }`}
      >
        <OctagonAlert className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
        <span>New</span>
      </span>
    );
  }
  if (status === 'acknowledged') {
    return (
      <span
        className={`inline-flex items-center gap-1.5 text-xs font-medium whitespace-nowrap ${
          surface === 'dark' ? 'text-[#FBBF24]' : 'text-[#D97706]'
        }`}
      >
        <Clock className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
        <span>Acknowledged</span>
      </span>
    );
  }
  return (
    <span
      className={`inline-flex items-center gap-1.5 text-xs font-medium whitespace-nowrap ${
        surface === 'dark' ? 'text-[#34D399]' : 'text-[#059669]'
      }`}
    >
      <CheckCircle2 className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
      <span>Resolved</span>
    </span>
  );
}

export function healthScoreTextColor(
  status: HealthStatus,
  surface: 'light' | 'dark' = 'light'
): string {
  if (status === 'critical') return surface === 'dark' ? 'text-[#F87171]' : 'text-[#DC2626]';
  if (status === 'warning') return surface === 'dark' ? 'text-[#FBBF24]' : 'text-[#D97706]';
  return surface === 'dark' ? 'text-[#34D399]' : 'text-[#059669]';
}

export function healthBarColor(status: HealthStatus): string {
  if (status === 'critical') return 'bg-[#EF4444]';
  if (status === 'warning') return 'bg-[#F59E0B]';
  return 'bg-[#10B981]';
}

export function formatUtcTime(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  const hh = String(date.getUTCHours()).padStart(2, '0');
  const mm = String(date.getUTCMinutes()).padStart(2, '0');
  const ss = String(date.getUTCSeconds()).padStart(2, '0');
  return `${hh}:${mm}:${ss} UTC`;
}

export function formatUtcShortDateTime(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  const month = date.toLocaleString('en-US', { month: 'short', timeZone: 'UTC' });
  const day = String(date.getUTCDate()).padStart(2, '0');
  const hh = String(date.getUTCHours()).padStart(2, '0');
  const mm = String(date.getUTCMinutes()).padStart(2, '0');
  return `${month} ${day}, ${hh}:${mm} UTC`;
}

export function formatDurationMinutes(minutes: number): string {
  if (minutes < 60) return `${minutes}m`;
  const hrs = Math.floor(minutes / 60);
  const mins = minutes % 60;
  return mins > 0 ? `${hrs}h ${mins}m` : `${hrs}h`;
}
