import { useState, type ReactNode } from 'react';
import {
  Activity,
  AlertTriangle,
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
  isSampleData,
  isRefreshing,
  onRefresh,
  children,
}: AppShellProps) {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const pageTitle =
    activeTab === 'overview'
      ? 'Athena Fleet'
      : activeTab === 'explorer'
      ? 'Vehicle Explorer'
      : 'Alert Center';

  const pageMeta =
    activeTab === 'explorer' && selectedVehicleId
      ? `${selectedVehicleId} · ${isSampleData ? 'Sample Data' : 'Live REST'}`
      : `${isSampleData ? 'Sample Prototype Data' : 'Live REST API'} · ${formatUtcShortDateTime(
          snapshotUtc
        )}`;

  const handleNavClick = (tab: NavigationTab) => {
    onSelectTab(tab);
    setMobileMenuOpen(false);
  };

  return (
    <div className="min-h-screen bg-[#F4F6FA] text-[#0D1014] flex">
      {/* Floating Obsidian Left Icon Rail (Desktop) */}
      <aside
        aria-label="Primary icon navigation"
        className="hidden lg:flex lg:flex-col lg:items-center lg:justify-between fixed left-3.5 top-3.5 bottom-3.5 w-[66px] bg-[#0D1014] rounded-[24px] py-3.5 px-2.5 shadow-[0_18px_40px_-14px_rgba(13,16,20,0.45)] z-30"
      >
        <div className="flex flex-col items-center gap-3 w-full">
          {/* White Logo Mark Square */}
          <button
            type="button"
            onClick={() => handleNavClick('overview')}
            title="Athena — Fleet Overview"
            aria-label="Athena Home"
            className="w-11 h-11 rounded-[14px] bg-white flex items-center justify-center shadow-xs hover:scale-[1.03] transition-transform cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3361FF]"
          >
            <svg
              width="20"
              height="20"
              viewBox="0 0 20 20"
              fill="none"
              aria-hidden="true"
            >
              <circle cx="10" cy="4.2" r="2.2" fill="#EF4444" />
              <circle cx="10" cy="10" r="2.2" fill="#F59E0B" />
              <circle cx="10" cy="15.8" r="2.2" fill="#10B981" />
              <path
                d="M4.2 15.8L7 4.2M15.8 15.8L13 4.2"
                stroke="#0D1014"
                strokeWidth="1.5"
                strokeLinecap="round"
                opacity="0.22"
              />
            </svg>
          </button>

          {/* Primary 3 Views */}
          <nav className="flex flex-col items-center gap-2 pt-2 w-full">
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <div key={item.id} className="relative group flex items-center">
                  <button
                    type="button"
                    onClick={() => handleNavClick(item.id)}
                    aria-label={item.label}
                    aria-current={isActive ? 'page' : undefined}
                    className={`w-11 h-11 rounded-[14px] flex items-center justify-center transition-all duration-150 cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3361FF] ${
                      isActive
                        ? 'bg-[#3361FF] text-white shadow-[0_8px_20px_-4px_rgba(51,97,255,0.65)]'
                        : 'text-[#7A869A] hover:text-white hover:bg-[#1A2029]'
                    }`}
                  >
                    <Icon className="w-[19px] h-[19px]" aria-hidden="true" />
                  </button>
                  {/* Hover Tooltip */}
                  <span className="pointer-events-none opacity-0 group-hover:opacity-100 translate-x-1 group-hover:translate-x-2 transition-all duration-150 absolute left-full ml-2 px-2.5 py-1.5 rounded-lg bg-[#0D1014] text-white text-xs font-medium whitespace-nowrap shadow-lg z-50">
                    {item.label}
                    {item.id === 'alerts' && newAlertCount > 0 ? ` (${newAlertCount})` : ''}
                  </span>
                </div>
              );
            })}
          </nav>

          {/* Subtle Divider matching reference rail */}
          <div className="w-7 h-px bg-[#1E242E] my-1" aria-hidden="true" />

          {/* Secondary Quick Operational Shortcuts */}
          <div className="flex flex-col items-center gap-2 w-full">
            <div className="relative group flex items-center">
              <button
                type="button"
                onClick={onJumpToCriticalVehicle}
                aria-label={`Inspect critical unit ${topCriticalVehicleId ?? ''}`}
                className="w-11 h-11 rounded-[14px] flex items-center justify-center text-[#7A869A] hover:text-[#F87171] hover:bg-[#1A2029] transition-colors cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3361FF]"
              >
                <Activity className="w-[18px] h-[18px]" aria-hidden="true" />
              </button>
              <span className="pointer-events-none opacity-0 group-hover:opacity-100 translate-x-1 group-hover:translate-x-2 transition-all duration-150 absolute left-full ml-2 px-2.5 py-1.5 rounded-lg bg-[#0D1014] text-white text-xs font-medium whitespace-nowrap shadow-lg z-50">
                Inspect Critical Unit {topCriticalVehicleId ? `(${topCriticalVehicleId})` : ''}
              </span>
            </div>

            <div className="relative group flex items-center">
              <button
                type="button"
                onClick={onJumpToCriticalAlerts}
                aria-label="Open critical alerts"
                className="w-11 h-11 rounded-[14px] flex items-center justify-center text-[#7A869A] hover:text-[#FBBF24] hover:bg-[#1A2029] transition-colors cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3361FF]"
              >
                <ShieldAlert className="w-[18px] h-[18px]" aria-hidden="true" />
              </button>
              <span className="pointer-events-none opacity-0 group-hover:opacity-100 translate-x-1 group-hover:translate-x-2 transition-all duration-150 absolute left-full ml-2 px-2.5 py-1.5 rounded-lg bg-[#0D1014] text-white text-xs font-medium whitespace-nowrap shadow-lg z-50">
                Active Fault Alerts ({criticalVehicleCount} crit units)
              </span>
            </div>
          </div>
        </div>

        {/* Bottom Rail Utility Action Button */}
        <div className="relative group flex items-center">
          <button
            type="button"
            onClick={onRefresh}
            disabled={isRefreshing}
            aria-label="Refresh telemetry snapshot"
            className="w-11 h-11 rounded-[14px] bg-[#1B2028] hover:bg-[#252C37] text-white flex items-center justify-center transition-colors disabled:opacity-50 cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3361FF]"
          >
            <RefreshCw
              className={`w-[17px] h-[17px] ${isRefreshing ? 'animate-spin' : ''}`}
              aria-hidden="true"
            />
          </button>
          <span className="pointer-events-none opacity-0 group-hover:opacity-100 translate-x-1 group-hover:translate-x-2 transition-all duration-150 absolute left-full ml-2 px-2.5 py-1.5 rounded-lg bg-[#0D1014] text-white text-xs font-medium whitespace-nowrap shadow-lg z-50">
            Refresh Snapshot
          </span>
        </div>
      </aside>

      {/* Mobile Navigation Drawer */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div
            className="fixed inset-0 bg-[#0D1014]/55 backdrop-blur-xs"
            onClick={() => setMobileMenuOpen(false)}
            aria-hidden="true"
          />
          <div className="relative w-64 max-w-[82vw] bg-[#0D1014] text-white flex flex-col h-full z-10 p-4 rounded-r-[24px]">
            <div className="flex items-center justify-between pb-4 border-b border-[#1E242E]">
              <div className="flex items-center gap-2.5">
                <div className="w-8 h-8 rounded-lg bg-white flex items-center justify-center">
                  <AlertTriangle className="w-4 h-4 text-[#0D1014]" aria-hidden="true" />
                </div>
                <span className="font-[var(--font-display)] text-base font-bold">Athena</span>
              </div>
              <button
                type="button"
                onClick={() => setMobileMenuOpen(false)}
                aria-label="Close navigation"
                className="p-2 text-[#7A869A] hover:text-white cursor-pointer"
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
                    className={`w-full flex items-center justify-between px-3.5 py-2.5 rounded-xl text-sm font-medium transition-colors whitespace-nowrap cursor-pointer ${
                      isActive
                        ? 'bg-[#3361FF] text-white'
                        : 'text-[#8B9BB4] hover:text-white hover:bg-[#1A2029]'
                    }`}
                  >
                    <span className="flex items-center gap-2.5">
                      <Icon className="w-4 h-4" aria-hidden="true" />
                      <span>{item.label}</span>
                    </span>
                    {item.id === 'alerts' && newAlertCount > 0 && (
                      <span className="font-mono text-xs">{newAlertCount}</span>
                    )}
                  </button>
                );
              })}
            </nav>
            <div className="pt-4 border-t border-[#1E242E] text-xs text-[#8B9BB4]">
              {isSampleData ? 'Static sample dataset (prototype)' : 'Python REST API'}
            </div>
          </div>
        </div>
      )}

      {/* Main Content Viewport */}
      <div className="flex-1 flex flex-col min-w-0 lg:pl-[92px]">
        {/* Airy Top Header inspired directly by the reference screenshots */}
        <header className="px-5 lg:px-8 pt-5 pb-3 flex items-center justify-between gap-4 max-w-[1480px] w-full mx-auto">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setMobileMenuOpen(true)}
              aria-label="Open navigation menu"
              className="lg:hidden p-2 -ml-1 rounded-xl bg-white border border-[#E8ECF2] text-[#0D1014] cursor-pointer"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="flex flex-wrap items-baseline gap-x-3 gap-y-0.5 min-w-0">
              <h1 className="text-[22px] sm:text-[25px] font-bold tracking-tight text-[#0D1014] whitespace-nowrap">
                {pageTitle}
              </h1>
              <span className="hidden sm:inline text-xs font-mono text-[#64748B] truncate">
                · {pageMeta}
              </span>
            </div>
          </div>

          {/* Right Zone: Clean single-line text nav links + 1 Royal Blue CTA */}
          <div className="flex items-center gap-5 shrink-0">
            <nav
              aria-label="Section switcher"
              className="hidden md:flex items-center gap-5 text-sm font-medium"
            >
              {NAV_ITEMS.map((item) => {
                const isActive = activeTab === item.id;
                return (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => handleNavClick(item.id)}
                    className={`transition-colors whitespace-nowrap shrink-0 cursor-pointer pb-0.5 border-b-2 ${
                      isActive
                        ? 'text-[#0D1014] border-[#3361FF]'
                        : 'text-[#64748B] border-transparent hover:text-[#0D1014]'
                    }`}
                  >
                    {item.label}
                  </button>
                );
              })}
            </nav>

            <button
              type="button"
              onClick={onRefresh}
              disabled={isRefreshing}
              className="inline-flex items-center gap-2 px-5 py-2.5 text-xs sm:text-sm font-medium text-white bg-[#3361FF] hover:bg-[#2550E6] disabled:opacity-60 rounded-full shadow-[0_8px_20px_-6px_rgba(51,97,255,0.55)] transition-all duration-150 whitespace-nowrap shrink-0 cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-[#3361FF]"
            >
              <RefreshCw
                className={`w-3.5 h-3.5 ${isRefreshing ? 'animate-spin' : ''}`}
                aria-hidden="true"
              />
              <span>Refresh Telemetry</span>
            </button>
          </div>
        </header>

        <main className="flex-1 px-5 lg:px-8 pb-10 pt-2 max-w-[1480px] w-full mx-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
