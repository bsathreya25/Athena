import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  OctagonAlert,
  Truck,
} from 'lucide-react';
import type { FleetOverviewPayload } from '../../types/athena';
import { HealthDistributionChart } from './HealthDistributionChart';
import { VehicleRankingPanel } from './VehicleRankingPanel';
import { VehicleRegistryTable } from './VehicleRegistryTable';
import { ActiveFaultRegister } from './ActiveFaultRegister';

interface FleetOverviewProps {
  data: FleetOverviewPayload;
  onSelectVehicle: (vehicleId: string) => void;
  onOpenAlertsForVehicle: (vehicleId: string) => void;
}

export function FleetOverview({
  data,
  onSelectVehicle,
  onOpenAlertsForVehicle,
}: FleetOverviewProps) {
  const { summary } = data;
  const totalSafe = summary.totalVehicles || 1;

  return (
    <div className="space-y-5">
      {/* 4-Card Bento KPI Strip: 1 Signature Obsidian Hero + 3 Crisp White Cards */}
      <section
        aria-label="Fleet health summary"
        className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4"
      >
        {/* Card 1: Obsidian Focal KPI Card */}
        <div className="bento-obsidian p-6 flex flex-col justify-between min-h-[148px]">
          <div className="flex items-start justify-between gap-3">
            <span className="text-xs font-medium text-[#94A3B8]">
              Fleet Health Index
            </span>
            <span className="w-9 h-9 rounded-xl bg-[#132F26] flex items-center justify-center shrink-0">
              <Activity className="w-4 h-4 text-[#10B981]" aria-hidden="true" />
            </span>
          </div>
          <div className="mt-4">
            <div className="flex items-baseline gap-1.5 font-mono tabular-nums">
              <span className="text-[32px] leading-none font-bold text-white tracking-tight">
                {summary.fleetHealthScore.toFixed(1)}
              </span>
              <span className="text-sm text-[#64748B]">/ 100</span>
            </div>
            <p className="mt-2 text-xs font-mono tabular-nums text-[#34D399]">
              {summary.activeFaultCount} active faults · {summary.inTransitCount} in transit
            </p>
          </div>
        </div>

        {/* Card 2: Total Vehicles */}
        <div className="bento-card p-6 flex flex-col justify-between min-h-[148px]">
          <div className="flex items-start justify-between gap-3">
            <span className="text-xs font-medium text-[#64748B]">
              Total Vehicles
            </span>
            <span className="w-9 h-9 rounded-xl bg-[#EEF4FF] flex items-center justify-center shrink-0">
              <Truck className="w-4 h-4 text-[#3361FF]" aria-hidden="true" />
            </span>
          </div>
          <div className="mt-4">
            <div className="font-mono tabular-nums text-[32px] leading-none font-bold text-[#0D1014] tracking-tight">
              {summary.totalVehicles}
            </div>
            <p className="mt-2 text-xs font-mono tabular-nums text-[#64748B]">
              {summary.inTransitCount} Transit · {summary.serviceBayCount} Service Bay
            </p>
          </div>
        </div>

        {/* Card 3: Healthy Vehicles */}
        <div className="bento-card p-6 flex flex-col justify-between min-h-[148px]">
          <div className="flex items-start justify-between gap-3">
            <span className="text-xs font-medium text-[#64748B]">
              Healthy Vehicles
            </span>
            <span className="w-9 h-9 rounded-xl bg-[#ECFDF5] flex items-center justify-center shrink-0">
              <CheckCircle2 className="w-4 h-4 text-[#059669]" aria-hidden="true" />
            </span>
          </div>
          <div className="mt-4">
            <div className="font-mono tabular-nums text-[32px] leading-none font-bold text-[#0D1014] tracking-tight">
              {summary.healthyCount}
            </div>
            <p className="mt-2 text-xs font-mono tabular-nums text-[#059669]">
              {((summary.healthyCount / totalSafe) * 100).toFixed(1)}% nominal operation
            </p>
          </div>
        </div>

        {/* Card 4: Warning & Critical Breakdown */}
        <div className="bento-card p-6 flex flex-col justify-between min-h-[148px]">
          <div className="flex items-start justify-between gap-3">
            <span className="text-xs font-medium text-[#64748B]">
              Warning &amp; Critical
            </span>
            <span className="w-9 h-9 rounded-xl bg-[#FEF2F2] flex items-center justify-center shrink-0">
              <OctagonAlert className="w-4 h-4 text-[#DC2626]" aria-hidden="true" />
            </span>
          </div>
          <div className="mt-4">
            <div className="flex items-baseline gap-4 font-mono tabular-nums">
              <span className="inline-flex items-baseline gap-1.5">
                <span className="text-[32px] leading-none font-bold text-[#D97706]">
                  {summary.warningCount}
                </span>
                <span className="text-xs font-sans font-medium text-[#D97706]">
                  Warn
                </span>
              </span>
              <span className="text-[#CBD5E1]" aria-hidden="true">
                /
              </span>
              <span className="inline-flex items-baseline gap-1.5">
                <span className="text-[32px] leading-none font-bold text-[#DC2626]">
                  {summary.criticalCount}
                </span>
                <span className="text-xs font-sans font-medium text-[#DC2626]">
                  Crit
                </span>
              </span>
            </div>
            <p className="mt-2 text-xs font-mono tabular-nums text-[#64748B] flex items-center gap-1.5">
              <AlertTriangle className="w-3.5 h-3.5 text-[#D97706] shrink-0" aria-hidden="true" />
              <span>
                {(
                  ((summary.warningCount + summary.criticalCount) / totalSafe) *
                  100
                ).toFixed(1)}
                % require attention
              </span>
            </p>
          </div>
        </div>
      </section>

      {/* Analytical Split: Obsidian Health Distribution + White Health Ranking */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5 items-stretch">
        <div className="xl:col-span-5 min-w-0">
          <HealthDistributionChart
            buckets={data.healthDistribution}
            totalVehicles={summary.totalVehicles}
            healthyCount={summary.healthyCount}
            warningCount={summary.warningCount}
            criticalCount={summary.criticalCount}
          />
        </div>
        <div className="xl:col-span-7 min-w-0">
          <VehicleRankingPanel
            vehicles={data.vehicles}
            onSelectVehicle={onSelectVehicle}
          />
        </div>
      </div>

      {/* Vehicle Registry */}
      <VehicleRegistryTable
        vehicles={data.vehicles}
        onSelectVehicle={onSelectVehicle}
      />

      {/* Active Fault Register */}
      <ActiveFaultRegister
        faults={data.activeFaultRegister}
        onInspectVehicle={onSelectVehicle}
        onOpenAlertsForVehicle={onOpenAlertsForVehicle}
      />
    </div>
  );
}
