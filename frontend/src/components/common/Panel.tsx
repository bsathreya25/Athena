import type { ReactNode } from 'react';

interface PanelProps {
  title: string;
  subtitle?: string;
  action?: ReactNode;
  children: ReactNode;
  className?: string;
  noPadding?: boolean;
  variant?: 'light' | 'obsidian';
}

export function Panel({
  title,
  subtitle,
  action,
  children,
  className = '',
  noPadding = false,
  variant = 'light',
}: PanelProps) {
  const isObsidian = variant === 'obsidian';

  return (
    <section
      className={`${
        isObsidian ? 'bento-obsidian text-white' : 'bento-card text-[#0D1014]'
      } flex flex-col min-w-0 overflow-hidden ${className}`}
    >
      <div
        className={`flex flex-wrap items-center justify-between gap-3 px-6 pt-5 ${
          noPadding ? 'pb-4 border-b' : 'pb-3'
        } ${isObsidian ? 'border-[#1E242E]' : 'border-[#EEF2F6]'}`}
      >
        <div className="min-w-0">
          <h2
            className={`text-[15px] font-bold tracking-tight truncate ${
              isObsidian ? 'text-white' : 'text-[#0D1014]'
            }`}
          >
            {title}
          </h2>
          {subtitle && (
            <p
              className={`text-xs font-mono mt-0.5 truncate ${
                isObsidian ? 'text-[#8B9BB4]' : 'text-[#64748B]'
              }`}
            >
              {subtitle}
            </p>
          )}
        </div>
        {action && <div className="flex items-center gap-2 shrink-0">{action}</div>}
      </div>
      <div className={noPadding ? 'flex-1 min-w-0' : 'px-6 pb-6 pt-2 flex-1 min-w-0'}>
        {children}
      </div>
    </section>
  );
}
