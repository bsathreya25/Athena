import { AlertTriangle, RotateCcw } from 'lucide-react';

export function DashboardSkeleton() {
  return (
    <div className="space-y-6 animate-pulse" aria-busy="true" aria-label="Loading fleet telemetry">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <div key={i} className="surface-panel p-5 space-y-3 h-32">
            <div className="h-3 w-24 bg-white/[0.06] rounded" />
            <div className="h-7 w-16 bg-white/[0.1] rounded" />
            <div className="h-3 w-32 bg-white/[0.04] rounded" />
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-4">
        {Array.from({ length: 5 }).map((_, i) => (
          <div key={i} className="surface-panel p-4 h-36 space-y-3">
            <div className="h-3.5 w-20 bg-white/[0.08] rounded" />
            <div className="h-6 w-14 bg-white/[0.1] rounded" />
            <div className="h-1.5 w-full bg-white/[0.06] rounded-full" />
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        <div className="xl:col-span-5 surface-panel h-72 p-5 space-y-4">
          <div className="h-4 w-40 bg-white/[0.08] rounded" />
          <div className="h-48 w-full bg-white/[0.04] rounded-xl" />
        </div>
        <div className="xl:col-span-7 surface-panel h-72 p-5 space-y-4">
          <div className="h-4 w-44 bg-white/[0.08] rounded" />
          <div className="h-48 w-full bg-white/[0.04] rounded-xl" />
        </div>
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
    <div className="rounded-2xl border border-[#EF4444]/30 bg-[#EF4444]/[0.08] p-4 sm:p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div className="flex items-start gap-3">
        <AlertTriangle className="w-5 h-5 text-[#EF4444] shrink-0 mt-0.5" aria-hidden="true" />
        <div>
          <h2 className="text-sm font-semibold text-[#F4F5F7]">
            Unable to retrieve fleet telemetry
          </h2>
          <p className="text-xs text-[#FCA5A5]/90 mt-1">{message}</p>
        </div>
      </div>
      <button
        type="button"
        onClick={onRetry}
        className="inline-flex items-center gap-2 px-4 py-2 text-xs font-medium text-[#F4F5F7] bg-[#16191F] hover:bg-[#1E222B] border border-white/[0.12] rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
      >
        <RotateCcw className="w-3.5 h-3.5" aria-hidden="true" />
        <span>Retry Connection</span>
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
      <p className="text-sm font-semibold text-[#F4F5F7]">{title}</p>
      <p className="text-xs text-[#8A94A6] mt-1.5 max-w-md mx-auto leading-relaxed">
        {description}
      </p>
      {actionLabel && onAction && (
        <button
          type="button"
          onClick={onAction}
          className="mt-4 inline-flex items-center justify-center px-4 py-2 text-xs font-medium text-[#F4F5F7] bg-[#16191F] hover:bg-[#1E222B] border border-white/[0.1] rounded-lg transition-colors whitespace-nowrap cursor-pointer"
        >
          {actionLabel}
        </button>
      )}
    </div>
  );
}
