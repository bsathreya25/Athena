import { AlertTriangle, RotateCcw } from 'lucide-react';

export function DashboardSkeleton() {
  return (
    <div className="space-y-5" aria-busy="true" aria-label="Loading fleet telemetry">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bento-obsidian p-6 space-y-3 h-36">
          <div className="h-3 w-24 bg-[#1E242E] rounded-md" />
          <div className="h-8 w-20 bg-[#1E242E] rounded-md" />
          <div className="h-3 w-32 bg-[#171C24] rounded-md" />
        </div>
        {Array.from({ length: 3 }).map((_, i) => (
          <div key={i} className="bento-card p-6 space-y-3 h-36">
            <div className="h-3 w-24 bg-[#EEF2F6] rounded-md" />
            <div className="h-8 w-16 bg-[#E2E8F0] rounded-md" />
            <div className="h-3 w-28 bg-[#F1F5F9] rounded-md" />
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        <div className="xl:col-span-5 bento-obsidian h-80 p-6 space-y-4">
          <div className="h-4 w-44 bg-[#1E242E] rounded-md" />
          <div className="h-56 w-full bg-[#171C24] rounded-xl" />
        </div>
        <div className="xl:col-span-7 bento-card h-80 p-6 space-y-3">
          <div className="h-4 w-44 bg-[#E2E8F0] rounded-md" />
          {Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="h-10 w-full bg-[#F4F6FA] rounded-xl" />
          ))}
        </div>
      </div>

      <div className="bento-card h-64 p-6 space-y-3">
        <div className="h-4 w-40 bg-[#E2E8F0] rounded-md" />
        {Array.from({ length: 4 }).map((_, i) => (
          <div key={i} className="h-10 w-full bg-[#F4F6FA] rounded-xl" />
        ))}
      </div>
    </div>
  );
}

export function ErrorBanner({
  message,
  onRetry,
}: {
  message: string;
  onRetry: () => void;
}) {
  return (
    <div className="bento-card border-[#FECACA] bg-[#FEF2F2] p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div className="flex items-start gap-3">
        <AlertTriangle className="w-5 h-5 text-[#DC2626] shrink-0 mt-0.5" aria-hidden="true" />
        <div>
          <h2 className="text-sm font-semibold text-[#0D1014]">
            Unable to retrieve fleet telemetry
          </h2>
          <p className="text-xs text-[#64748B] mt-1">{message}</p>
        </div>
      </div>
      <button
        type="button"
        onClick={onRetry}
        className="inline-flex items-center gap-2 px-4 py-2 text-xs font-medium text-white bg-[#0D1014] hover:bg-[#1E242E] rounded-full transition-colors whitespace-nowrap shrink-0 cursor-pointer"
      >
        <RotateCcw className="w-3.5 h-3.5" aria-hidden="true" />
        <span>Retry Request</span>
      </button>
    </div>
  );
}

export function EmptyState({
  title,
  description,
  actionLabel,
  onAction,
}: {
  title: string;
  description: string;
  actionLabel?: string;
  onAction?: () => void;
}) {
  return (
    <div className="py-12 px-6 text-center">
      <p className="text-sm font-semibold text-[#0D1014]">{title}</p>
      <p className="text-xs text-[#64748B] mt-1 max-w-md mx-auto">{description}</p>
      {actionLabel && onAction && (
        <button
          type="button"
          onClick={onAction}
          className="mt-4 inline-flex items-center justify-center px-5 py-2 text-xs font-medium text-white bg-[#0D1014] hover:bg-[#1E242E] rounded-full transition-colors whitespace-nowrap cursor-pointer"
        >
          {actionLabel}
        </button>
      )}
    </div>
  );
}
