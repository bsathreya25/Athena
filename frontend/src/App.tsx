/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { useCallback, useEffect, useMemo, useState } from 'react';
import { AppShell } from './components/layout/AppShell';
import { DashboardSkeleton, ErrorBanner } from './components/common/StateViews';
import { LiveDashboard } from './components/LiveDashboard';
import { fetchBackendAlerts, fetchBackendFleet, fetchBackendVehicleHistory } from './services/liveAthenaApi';
import type { BackendAlert, BackendFleetResponse, BackendVehicleHistoryResponse } from './types/athenaApi';
import type { NavigationTab } from './types/athena';

export default function App() {
  const [activeTab, setActiveTab] = useState<NavigationTab>('overview');
  const [fleetData, setFleetData] = useState<BackendFleetResponse | null>(null);
  const [alerts, setAlerts] = useState<BackendAlert[]>([]);
  const [history, setHistory] = useState<BackendVehicleHistoryResponse | null>(null);
  const [selectedVehicleId, setSelectedVehicleId] = useState('');
  const [alertVehicleFilter, setAlertVehicleFilter] = useState('');
  const [alertSeverityFilter, setAlertSeverityFilter] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadAthenaData = useCallback(async (manual = false) => {
    try {
      if (manual) setIsRefreshing(true);
      else setIsLoading(true);
      setErrorMessage(null);
      const [fleet, alertResponse] = await Promise.all([
        fetchBackendFleet(),
        fetchBackendAlerts({ limit: 500 }),
      ]);
      setFleetData(fleet);
      setAlerts(alertResponse.alerts);
      setSelectedVehicleId(current =>
        fleet.vehicles.some(v => v.asset_id === current)
          ? current
          : fleet.vehicles[0]?.asset_id ?? ''
      );
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : 'Unable to load Athena data.');
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  }, []);

  useEffect(() => { void loadAthenaData(); }, [loadAthenaData]);

  useEffect(() => {
    if (!selectedVehicleId) {
      setHistory(null);
      return;
    }
    let cancelled = false;
    fetchBackendVehicleHistory(selectedVehicleId, 100)
      .then(data => { if (!cancelled) setHistory(data); })
      .catch(error => { if (!cancelled) setErrorMessage(error instanceof Error ? error.message : 'Unable to load vehicle history.'); });
    return () => { cancelled = true; };
  }, [selectedVehicleId]);

  const vehicles = fleetData?.vehicles ?? [];
  const topCriticalVehicleId = useMemo(() => {
    const ranked = [...vehicles].filter(v => v.health_score != null).sort((a,b) => (a.health_score ?? 101) - (b.health_score ?? 101));
    return ranked[0]?.asset_id;
  }, [vehicles]);
  const newAlertCount = alerts.filter(a => a.event_type === 'NEW').length;
  const criticalVehicleCount = vehicles.filter(v => v.status === 'CRITICAL').length;
  const snapshotUtc = vehicles.reduce((latest, v) => v.timestamp > latest ? v.timestamp : latest, '');

  const selectVehicle = useCallback((id: string) => {
    setSelectedVehicleId(id);
    setActiveTab('explorer');
  }, []);

  const openVehicleAlerts = useCallback((id: string) => {
    setAlertVehicleFilter(id);
    setAlertSeverityFilter('');
    setActiveTab('alerts');
  }, []);

  const jumpToCriticalVehicle = useCallback(() => {
    if (topCriticalVehicleId) setSelectedVehicleId(topCriticalVehicleId);
    setActiveTab('explorer');
  }, [topCriticalVehicleId]);

  const jumpToCriticalAlerts = useCallback(() => {
    setAlertVehicleFilter('');
    setAlertSeverityFilter('CRITICAL');
    setActiveTab('alerts');
  }, []);

  return (
    <AppShell
      activeTab={activeTab}
      onSelectTab={setActiveTab}
      selectedVehicleId={selectedVehicleId}
      topCriticalVehicleId={topCriticalVehicleId}
      onJumpToCriticalVehicle={jumpToCriticalVehicle}
      onJumpToCriticalAlerts={jumpToCriticalAlerts}
      newAlertCount={newAlertCount}
      criticalVehicleCount={criticalVehicleCount}
      snapshotUtc={snapshotUtc || new Date().toISOString()}
      isSampleData={false}
      isRefreshing={isRefreshing}
      onRefresh={() => void loadAthenaData(true)}
    >
      {errorMessage && <div className="mb-5"><ErrorBanner message={errorMessage} onRetry={() => void loadAthenaData()} /></div>}
      {isLoading || !fleetData ? <DashboardSkeleton /> : (
        <LiveDashboard
          activeTab={activeTab}
          vehicles={vehicles}
          alerts={alerts}
          selectedVehicleId={selectedVehicleId}
          history={history}
          alertVehicleFilter={alertVehicleFilter}
          alertSeverityFilter={alertSeverityFilter}
          onSelectVehicle={setSelectedVehicleId}
          onAlertVehicleFilterChange={setAlertVehicleFilter}
          onAlertSeverityFilterChange={setAlertSeverityFilter}
          onOpenVehicleAlerts={openVehicleAlerts}
        />
      )}
    </AppShell>
  );
}
