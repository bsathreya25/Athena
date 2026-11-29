import { useState, type ReactNode } from 'react';
import {
  Activity,
  Bell,
  Gauge,
  LayoutGrid,
  Menu,
  RefreshCw,
  ShieldAlert,
  X,
} from 'lucide-react';
import type { NavigationTab } from '../../types/athena';
import { formatUtcShortDateTime } from '../common/StatusIndicator';

interface AppShellProps {
  activeTab: NavigationTab;
  onSelectTab: (tab: NavigationTab) => void;
  selectedVehicleId?: string;
  topCriticalVehicleId?: string;
  onJumpToCriticalVehicle: () => void;
  onJumpToCriticalAlerts: () => void;
  newAlertCount: number;
  criticalVehicleCount: number;
  snapshotUtc: string;
  isSampleData: boolean;
  isRefreshing: boolean;
  onRefresh: () => void;
  children: ReactNode;
}

const NAV_ITEMS: {
  id: NavigationTab;
  label: string;
  icon: typeof LayoutGrid;
}[] = [
  { id: 'overview', label: 'Fleet Overview', icon: LayoutGrid },
  { id: 'explorer', label: 'Vehicle Explorer', icon: Gauge },
  { id: 'alerts', label: 'Alert Center', icon: Bell },
];

export function AppShell({
  activeTab,
  onSelectTab,
  selectedVehicleId,
  topCriticalVehicleId,
  onJumpToCriticalVehicle,
  onJumpToCriticalAlerts,
  newAlertCount,
  criticalVehicleCount,
  snapshotUtc,
  isRefreshing,
  onRefresh,
  children,
}: AppShellProps) {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const handleNavClick = (tab: NavigationTab) => {
    onSelectTab(tab);
    setMobileMenuOpen(false);
  };

  return (
    <div className="min-h-screen bg-[#090A0C] text-[#F4F5F7] flex flex-col">
      {/* Sticky Top Navigation Header */}
      <header className="sticky top-0 z-30 bg-[#090A0C]/90 backdrop-blur-md border-b border-white/[0.08]">
        <div className="max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
          {/* Brand Identity + Primary Navigation */}
          <div className="flex items-center gap-6 min-w-0">
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={() => setMobileMenuOpen(true)}
                aria-label="Open navigation menu"
                className="md:hidden p-2 -ml-2 rounded-lg border border-white/[0.08] bg-[#111317] text-[#F4F5F7] hover:bg-[#16191F] cursor-pointer"
              >
                <Menu className="w-4 h-4" />
              </button>

              <button
                type="button"
                onClick={() => handleNavClick('overview')}
                className="flex items-center gap-2.5 text-left group cursor-pointer focus-visible:outline-none"
              >
                <span className="w-7 h-7 rounded-lg bg-[#16191F] border border-white/[0.12] flex items-center justify-center group-hover:border-white/[0.22] transition-colors">
                  <svg
                    width="14"
                    height="14"
                    viewBox="0 0 16 16"
                    fill="none"
                    aria-hidden="true"
                  >
                    <path
                      d="M8 2L13.5 13.5H10.8L8 7.4L5.2 13.5H2.5L8 2Z"
                      fill="#F4F5F7"
                    />
                    <circle cx="8" cy="12.2" r="1.4" fill="#3B82F6" />
                  </svg>
                </span>
                <div className="flex items-baseline gap-2">
                  <span className="font-[var(--font-display)] text-[15px] font-bold tracking-[0.14em] text-[#F4F5F7]">
                    ATHENA
                  </span>
                  <span className="hidden xl:inline text-[11px] font-mono text-[#5A6475]">
                    FLEET INTELLIGENCE
                  </span>
                </div>
              </button>
            </div>

            <div className="hidden md:block h-4 w-px bg-white/[0.08]" aria-hidden="true" />

            {/* Segmented Section Switcher */}
            <nav
              aria-label="Primary sections"
              className="hidden md:flex items-center p-1 rounded-xl bg-[#111317] border border-white/[0.07]"
            >
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                const isActive = activeTab === item.id;
                return (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => handleNavClick(item.id)}
                    aria-current={isActive ? 'page' : undefined}
                    className={`inline-flex items-center gap-2 px-3.5 py-1.5 rounded-lg text-xs font-medium transition-all duration-150 whitespace-nowrap cursor-pointer ${
                      isActive
                        ? 'bg-[#1D2129] text-[#F4F5F7] shadow-xs border border-white/[0.08]'
                        : 'text-[#8A94A6] hover:text-[#F4F5F7] border border-transparent'
                    }`}
                  >
                    <Icon
                      className={`w-3.5 h-3.5 ${
                        isActive ? 'text-[#3B82F6]' : 'text-[#5A6475]'
                      }`}
                      aria-hidden="true"
                    />
                    <span>{item.label}</span>
                    {item.id === 'alerts' && newAlertCount > 0 && (
                      <span
                        className={`ml-0.5 px-1.5 py-0.2 rounded-full font-mono text-[10px] tabular-nums ${
                          isActive
                            ? 'bg-[#EF4444]/20 text-[#FCA5A5]'
                            : 'bg-white/[0.06] text-[#8A94A6]'
                        }`}
                      >
                        {newAlertCount}
                      </span>
                    )}
                    {item.id === 'explorer' && selectedVehicleId && isActive && (
                      <span className="font-mono text-[10px] text-[#8A94A6] pl-0.5">
                        · {selectedVehicleId}
                      </span>
                    )}
                  </button>
                );
              })}
            </nav>
          </div>

          {/* Right Status & Controls */}
          <div className="flex items-center gap-2.5 sm:gap-3 shrink-0">
            {/* Critical Quick-Jump Pill */}
            {criticalVehicleCount > 0 && (
              <button
                type="button"
                onClick={
                  activeTab === 'alerts'
                    ? onJumpToCriticalVehicle
                    : onJumpToCriticalAlerts
                }
                title={
                  topCriticalVehicleId
                    ? `Priority unit: ${topCriticalVehicleId}`
                    : 'View critical alerts'
                }
                className="hidden sm:inline-flex items-center gap-2 px-3 py-1.5 rounded-lg bg-[#EF4444]/10 border border-[#EF4444]/25 text-xs font-medium text-[#FCA5A5] hover:bg-[#EF4444]/15 transition-colors cursor-pointer"
              >
                <ShieldAlert className="w-3.5 h-3.5 text-[#EF4444]" aria-hidden="true" />
                <span className="font-mono tabular-nums">
                  {criticalVehicleCount} Critical
                </span>
              </button>
            )}

            {/* Live Stream Sync Status */}
            <div className="hidden lg:flex items-center gap-2 px-3 py-1.5 rounded-lg bg-[#111317] border border-white/[0.06] text-xs font-mono text-[#8A94A6]">
              <span className="relative flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[#10B981] opacity-60" />
                <span className="relative inline-flex rounded-full h-2 w-2 bg-[#10B981]" />
              </span>
              <span className="text-[#D1D5DB]">SYNC</span>
              <span className="text-[#5A6475]">·</span>
              <span className="tabular-nums">{formatUtcShortDateTime(snapshotUtc)}</span>
            </div>

            {/* Manual Refresh Button */}
            <button
              type="button"
              onClick={onRefresh}
              disabled={isRefreshing}
              aria-label="Refresh telemetry"
              className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-lg bg-[#16191F] hover:bg-[#1E222B] border border-white/[0.1] hover:border-white/[0.18] text-xs font-medium text-[#F4F5F7] disabled:opacity-50 transition-all duration-150 whitespace-nowrap cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3B82F6]"
            >
              <RefreshCw
                className={`w-3.5 h-3.5 text-[#8A94A6] ${
                  isRefreshing ? 'animate-spin text-[#3B82F6]' : ''
                }`}
                aria-hidden="true"
              />
              <span>Refresh</span>
            </button>
          </div>
        </div>
      </header>

      {/* Mobile Navigation Drawer */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-50 md:hidden flex">
          <div
            className="fixed inset-0 bg-black/70 backdrop-blur-xs"
            onClick={() => setMobileMenuOpen(false)}
            aria-hidden="true"
          />
          <div className="relative w-72 max-w-[82vw] bg-[#111317] border-r border-white/[0.08] text-[#F4F5F7] flex flex-col h-full z-10 p-5">
            <div className="flex items-center justify-between pb-4 border-b border-white/[0.08]">
              <span className="font-[var(--font-display)] text-sm font-bold tracking-[0.14em]">
                ATHENA
              </span>
              <button
                type="button"
                onClick={() => setMobileMenuOpen(false)}
                aria-label="Close menu"
                className="p-1.5 rounded-lg text-[#8A94A6] hover:text-white hover:bg-white/[0.06] cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <nav className="flex-1 py-4 space-y-1.5" aria-label="Mobile navigation">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                const isActive = activeTab === item.id;
                return (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => handleNavClick(item.id)}
                    className={`w-full flex items-center justify-between px-3.5 py-2.5 rounded-xl text-xs font-medium transition-colors cursor-pointer ${
                      isActive
                        ? 'bg-[#1D2129] text-white border border-white/[0.08]'
                        : 'text-[#8A94A6] hover:text-white hover:bg-white/[0.04]'
                    }`}
                  >
                    <span className="flex items-center gap-2.5">
                      <Icon className="w-4 h-4 text-[#3B82F6]" aria-hidden="true" />
                      <span>{item.label}</span>
                    </span>
                    {item.id === 'alerts' && newAlertCount > 0 && (
                      <span className="font-mono text-[11px] px-2 py-0.5 rounded-full bg-[#EF4444]/15 text-[#FCA5A5]">
                        {newAlertCount}
                      </span>
                    )}
                  </button>
                );
              })}
            </nav>

            <div className="pt-4 border-t border-white/[0.08] space-y-2 text-xs text-[#8A94A6]">
              <div className="flex items-center gap-2 font-mono">
                <Activity className="w-3.5 h-3.5 text-[#10B981]" />
                <span>FastAPI Live Stream</span>
              </div>
              <div className="font-mono text-[11px] text-[#5A6475]">
                {formatUtcShortDateTime(snapshotUtc)}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Main Content Area */}
      <main className="flex-1 w-full max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8">
        {children}
      </main>
    </div>
  );
}
