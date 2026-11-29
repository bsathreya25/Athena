import type { BackendAlert, BackendVehicle, BackendVehicleHistoryResponse } from '../types/athenaApi';
import type { NavigationTab } from '../types/athena';

interface Props {
  activeTab: NavigationTab;
  vehicles: BackendVehicle[];
  alerts: BackendAlert[];
  selectedVehicleId: string;
  history: BackendVehicleHistoryResponse | null;
  alertVehicleFilter: string;
  alertSeverityFilter: string;
  onSelectVehicle: (id: string) => void;
  onAlertVehicleFilterChange: (id: string) => void;
  onAlertSeverityFilterChange: (severity: string) => void;
  onOpenVehicleAlerts: (id: string) => void;
}

const panel = 'rounded-xl border border-white/10 bg-[#111923] p-5';
const muted = 'text-sm text-slate-400';

function Status({ value }: { value: string }) {
  const color =
    value === 'CRITICAL' ? 'text-rose-300 bg-rose-500/10' :
    value === 'WARNING' ? 'text-amber-300 bg-amber-500/10' :
    value === 'HEALTHY' ? 'text-emerald-300 bg-emerald-500/10' :
    'text-slate-300 bg-slate-500/10';

  return <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${color}`}>{value.replace('_', ' ')}</span>;
}

function number(value: number | undefined | null, digits = 1) {
  return value == null || !Number.isFinite(value) ? '—' : value.toFixed(digits);
}

function timestamp(value: string) {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString();
}

function Metric({ label, value }: { label: string; value: string | number }) {
  return <div className={panel}><p className={muted}>{label}</p><p className="mt-2 text-3xl font-semibold text-white">{value}</p></div>;
}

function Overview({ vehicles, onSelectVehicle, onOpenVehicleAlerts }: Props) {
  const scores = vehicles.map(v => v.health_score).filter((v): v is number => v != null);
  const average = scores.length ? Math.round(scores.reduce((a, b) => a + b, 0) / scores.length) : '—';
  const critical = vehicles.filter(v => v.status === 'CRITICAL').length;
  const warning = vehicles.filter(v => v.status === 'WARNING').length;
  const healthy = vehicles.filter(v => v.status === 'HEALTHY').length;
  const issues = vehicles.reduce((n, v) => n + Object.keys(v.active_issues ?? {}).length, 0);

  return <div className="space-y-6">
    <div><p className="text-sm uppercase tracking-widest text-cyan-700">Live telemetry</p><h1 className="mt-2 text-3xl font-semibold text-[#0D1014]">Fleet Overview</h1><p className="mt-1 text-sm text-[#64748B]">Live vehicle health from the Athena backend.</p></div>
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <Metric label="Vehicles reporting" value={vehicles.length} />
      <Metric label="Average health" value={average === '—' ? average : `${average}/100`} />
      <Metric label="Active issues" value={issues} />
      <Metric label="Critical vehicles" value={critical} />
    </div>
    <div className={`${panel} grid grid-cols-3 gap-3`}>
      <div><p className={muted}>Healthy</p><p className="mt-1 text-2xl font-semibold text-emerald-300">{healthy}</p></div>
      <div><p className={muted}>Warning</p><p className="mt-1 text-2xl font-semibold text-amber-300">{warning}</p></div>
      <div><p className={muted}>Critical</p><p className="mt-1 text-2xl font-semibold text-rose-300">{critical}</p></div>
    </div>
    <section className={panel}>
      <h2 className="text-lg font-semibold text-white">Vehicle health register</h2>
      <p className={`${muted} mb-4`}>Select an asset to inspect its telemetry.</p>
      <div className="overflow-x-auto"><table className="w-full min-w-[700px] text-left text-sm">
        <thead className="text-xs uppercase text-slate-500"><tr>{['Asset','Model','Health','Status','Engine °C','Oil PSI','Issues',''].map(x => <th key={x} className="pb-3">{x}</th>)}</tr></thead>
        <tbody className="divide-y divide-white/5">{vehicles.map(v => <tr key={v.asset_id} className="text-slate-300">
          <td className="py-3 font-semibold text-white">{v.asset_id}</td>
          <td>{v.telemetry.make_model ?? '—'}</td>
          <td>{v.health_score == null ? '—' : `${v.health_score}/100`}</td>
          <td><Status value={v.status} /></td>
          <td>{number(v.telemetry.engine?.engine_temp_c)}</td>
          <td>{number(v.telemetry.engine?.oil_pressure_psi)}</td>
          <td>{Object.keys(v.active_issues ?? {}).length}</td>
          <td><button className="text-cyan-300" onClick={() => onSelectVehicle(v.asset_id)}>Inspect</button><button className="ml-3 text-slate-400" onClick={() => onOpenVehicleAlerts(v.asset_id)}>Events</button></td>
        </tr>)}</tbody>
      </table></div>
      {vehicles.length === 0 && <p className={muted}>No vehicles returned by the API.</p>}
    </section>
    <section className={panel}><h2 className="mb-3 text-lg font-semibold text-white">Active fault register</h2>
      {vehicles.flatMap(v => Object.entries(v.active_issues ?? {}).map(([id, issue]) => <div key={`${v.asset_id}-${id}`} className="flex justify-between gap-3 border-b border-white/5 py-3"><div><p className="text-white">{issue.message}</p><p className={muted}>{v.asset_id} · {id}</p></div><Status value={issue.severity} /></div>))}
      {issues === 0 && <p className={muted}>No active issues reported.</p>}
    </section>
  </div>;
}

function Explorer({ vehicles, selectedVehicleId, onSelectVehicle, history, onOpenVehicleAlerts }: Props) {
  const v = vehicles.find(x => x.asset_id === selectedVehicleId) ?? vehicles[0];
  if (!v) return <div className={panel}>No vehicle data available.</div>;

  const sensors: [string, number | undefined, string][] = [
    ['Engine temperature', v.telemetry.engine?.engine_temp_c, '°C'],
    ['Coolant temperature', v.telemetry.engine?.coolant_temp_c, '°C'],
    ['Oil pressure', v.telemetry.engine?.oil_pressure_psi, 'PSI'],
    ['Oil temperature', v.telemetry.engine?.oil_temp_c, '°C'],
    ['Engine RPM', v.telemetry.engine?.engine_rpm, 'RPM'],
    ['Engine load', v.telemetry.engine?.engine_load_pct, '%'],
    ['Coolant level', v.telemetry.cooling?.coolant_level_pct, '%'],
    ['Battery voltage', v.telemetry.electrical?.battery_voltage, 'V'],
    ['Transmission temperature', v.telemetry.transmission?.transmission_temp_c, '°C'],
    ['Front brake temperature', v.telemetry.brakes?.brake_temp_front_c, '°C'],
    ['Rear brake temperature', v.telemetry.brakes?.brake_temp_rear_c, '°C'],
    ['Odometer', v.telemetry.odometer_km, 'km'],
  ];

  return <div className="space-y-6">
    <div className="flex flex-wrap items-end justify-between gap-4"><div><p className="text-sm uppercase tracking-widest text-cyan-700">Asset diagnostics</p><h1 className="mt-2 text-3xl font-semibold text-[#0D1014]">Vehicle Explorer</h1></div>
      <select value={v.asset_id} onChange={e => onSelectVehicle(e.target.value)} className="rounded-lg border border-white/10 bg-[#111923] px-4 py-3 text-white">{vehicles.map(x => <option key={x.asset_id} value={x.asset_id}>{x.asset_id}</option>)}</select>
    </div>
    <section className={`${panel} flex flex-wrap items-center justify-between gap-4`}><div><h2 className="text-xl font-semibold text-white">{v.asset_id}</h2><p className={muted}>{v.telemetry.make_model ?? 'Model not supplied'} · Device {v.telemetry.device_id ?? '—'}</p><p className={`${muted} mt-2`}>Last telemetry: {timestamp(v.timestamp)}</p></div><div className="flex items-center gap-4"><p className="text-3xl font-semibold text-white">{v.health_score == null ? '—' : `${v.health_score}/100`}</p><Status value={v.status} /></div></section>
    <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">{sensors.map(([label, value, unit]) => <div key={label} className={panel}><p className={muted}>{label}</p><p className="mt-2 text-2xl font-semibold text-white">{number(value, 2)} <span className="text-sm font-normal text-slate-400">{value == null ? '' : unit}</span></p></div>)}</section>
    <section className={panel}><div className="mb-3 flex justify-between"><h2 className="text-lg font-semibold text-white">Active issues</h2><button className="text-sm text-cyan-300" onClick={() => onOpenVehicleAlerts(v.asset_id)}>View events</button></div>
      {Object.entries(v.active_issues ?? {}).map(([id, issue]) => <div key={id} className="flex justify-between gap-3 border-b border-white/5 py-3"><div><p className="text-white">{issue.message}</p><p className={muted}>{id}</p></div><Status value={issue.severity} /></div>)}
      {Object.keys(v.active_issues ?? {}).length === 0 && <p className={muted}>No active issues reported.</p>}
    </section>
    <section className={panel}><h2 className="text-lg font-semibold text-white">Diagnostic trouble codes</h2>{v.telemetry.diagnostic_trouble_codes?.length ? <div className="mt-3 flex flex-wrap gap-2">{v.telemetry.diagnostic_trouble_codes.map(code => <span key={code} className="rounded-md bg-amber-500/10 px-3 py-2 text-sm text-amber-200">{code}</span>)}</div> : <p className={`${muted} mt-2`}>No DTCs supplied in the latest telemetry.</p>}</section>
    <section className={panel}><div className="mb-3 flex justify-between"><h2 className="text-lg font-semibold text-white">Telemetry history</h2><span className={muted}>{history?.count ?? 0} records</span></div>
      {!history?.records.length ? <p className={muted}>No history records loaded.</p> : <div className="overflow-x-auto"><table className="w-full min-w-[620px] text-left text-sm"><thead className="text-xs uppercase text-slate-500"><tr>{['Timestamp','Health','Status','Engine °C','Oil PSI','Battery V'].map(x => <th key={x} className="pb-3">{x}</th>)}</tr></thead><tbody className="divide-y divide-white/5">{[...history.records].reverse().slice(0,50).map((r,i) => <tr key={`${r.timestamp}-${i}`} className="text-slate-300"><td className="py-2">{timestamp(r.timestamp)}</td><td>{r.health_score ?? '—'}</td><td><Status value={r.status} /></td><td>{number(r.telemetry.engine?.engine_temp_c)}</td><td>{number(r.telemetry.engine?.oil_pressure_psi)}</td><td>{number(r.telemetry.electrical?.battery_voltage)}</td></tr>)}</tbody></table></div>}
    </section>
  </div>;
}

function Alerts({ alerts, vehicles, alertVehicleFilter, alertSeverityFilter, onAlertVehicleFilterChange, onAlertSeverityFilterChange }: Props) {
  const filtered = alerts.filter(a => (!alertVehicleFilter || a.asset_id === alertVehicleFilter) && (!alertSeverityFilter || a.severity === alertSeverityFilter));
  return <div className="space-y-6"><div><p className="text-sm uppercase tracking-widest text-cyan-700">Event stream</p><h1 className="mt-2 text-3xl font-semibold text-[#0D1014]">Alert Center</h1><p className="mt-1 text-sm text-[#64748B]">Backend lifecycle events. This view is read-only.</p></div>
    <section className={`${panel} flex flex-wrap items-center gap-3`}>
      <select value={alertVehicleFilter} onChange={e => onAlertVehicleFilterChange(e.target.value)} className="rounded-lg border border-white/10 bg-[#0b121a] px-3 py-2 text-white"><option value="">All vehicles</option>{vehicles.map(v => <option key={v.asset_id} value={v.asset_id}>{v.asset_id}</option>)}</select>
      <select value={alertSeverityFilter} onChange={e => onAlertSeverityFilterChange(e.target.value)} className="rounded-lg border border-white/10 bg-[#0b121a] px-3 py-2 text-white"><option value="">All severities</option><option value="CRITICAL">Critical</option><option value="WARNING">Warning</option><option value="INFO">Info</option></select>
      <span className={`${muted} ml-auto`}>{filtered.length} of {alerts.length} events</span>
    </section>
    <section className={panel}><div className="overflow-x-auto"><table className="w-full min-w-[820px] text-left text-sm"><thead className="text-xs uppercase text-slate-500"><tr>{['Event','Asset','Issue','Severity','Timestamp','Message'].map(x => <th key={x} className="pb-3">{x}</th>)}</tr></thead><tbody className="divide-y divide-white/5">{filtered.map(a => <tr key={a.id} className="text-slate-300"><td className="py-3">{a.event_type}<p className="text-xs text-slate-500">#{a.id}</p></td><td className="font-medium text-white">{a.asset_id}</td><td>{a.issue_id}</td><td><Status value={a.severity} /></td><td>{timestamp(a.timestamp)}</td><td className="max-w-sm">{a.message}</td></tr>)}</tbody></table></div>{filtered.length === 0 && <p className={muted}>No events match these filters.</p>}</section>
  </div>;
}

export function LiveDashboard(props: Props) {
  if (props.activeTab === 'explorer') return <Explorer {...props} />;
  if (props.activeTab === 'alerts') return <Alerts {...props} />;
  return <Overview {...props} />;
}
