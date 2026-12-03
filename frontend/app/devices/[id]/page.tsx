'use client';

// convert this to a client component so it can use hooks (useState, useEffect,
// useTelemetry) to fetch device data and stream live telemetry.
// in Next.js 15 App Router, params is a Promise even in client components;
// React.use() unwraps it synchronously within the render so the page can read
// the dynamic segment without adding an extra async wrapper.

import PageHeader from '@/components/ui/PageHeader';
import Card from '@/components/ui/Card';
import Link from 'next/link';
import { use, useState, useEffect } from 'react';
import type { Alert, Device } from '../../../types/index';
import api from '../../../lib/api';
import { useTelemetry } from '../../../hooks/useTelemetry';
import { API_BASE_URL } from '../../../lib/apiBase';

import SensorGrid from '../../../components/dashboard/SensorGrid';
import TelemetryChart from '../../../components/TelemetryChart';
import StatusBadge from '../../../components/ui/StatusBadge';
import LoadingSkeleton from '../../../components/ui/LoadingSkeleton';
import ErrorToast from '../../../components/ui/ErrorToast';
import { useToast } from '../../../hooks/useToast';

interface PageProps {
  params: Promise<{ id: string }>;
}

interface UserSummary {
  id: string;
  name: string | null;
  email: string;
  role: string;
}

const ALERT_SEVERITY: Record<Alert['severity'], string> = {
  info: 'text-primary-700 dark:text-primary-300',
  warning: 'text-warning-700 dark:text-warning-400',
  critical: 'text-critical-700 dark:text-critical-400',
};

function getTokenRole(): string | null {
  if (typeof window === 'undefined') return null;
  const token = localStorage.getItem('token');
  if (!token) return null;
  try {
    const payload = JSON.parse(atob(token.split('.')[1]));
    return payload.role ?? null;
  } catch {
    return null;
  }
}

export default function DeviceDetailPage({ params }: PageProps) {
  const { id } = use(params);
  const { addToast } = useToast();

  const [device, setDevice]   = useState<Device | null>(null);
  const [devErr, setDevErr]   = useState<string | null>(null);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [alertErr, setAlertErr] = useState<string | null>(null);
  const [alertsLoading, setAlertsLoading] = useState(true);
  const [loading, setLoading] = useState(true);
  const [users, setUsers]     = useState<UserSummary[]>([]);
  const [savingOwner, setSavingOwner] = useState(false);
  const [newTag, setNewTag]           = useState('');
  const [savingTag, setSavingTag]     = useState(false);

  const isAdmin = getTokenRole() === 'admin';

  // fetch only device metadata here - the latest reading comes from the
  // useTelemetry poll below so the sensor grid auto-updates every 5 seconds.
  useEffect(() => {
    api.get<Device>(`/devices/${id}`)
      .then((res) => { setDevice(res.data); })
      .catch((err: unknown) => {
        const message = err instanceof Error ? err.message : 'Failed to load device';
        setDevErr(message);
      })
      .finally(() => setLoading(false));
  }, [id]);

  useEffect(() => {
    let active = true;
    api.get<Alert[]>(`/alerts/${id}`)
      .then((res) => {
        if (active) setAlerts(res.data);
      })
      .catch((err: unknown) => {
        if (active) {
          setAlertErr(err instanceof Error ? err.message : 'Failed to load alert history');
        }
      })
      .finally(() => {
        if (active) setAlertsLoading(false);
      });
    return () => { active = false; };
  }, [id]);

  // fetch the user list once so the owner picker dropdown is populated.
  // only admins see this picker so this request is skipped for other roles.
  useEffect(() => {
    if (!isAdmin) return;
    api.get<UserSummary[]>('/auth/users').then((r) => setUsers(r.data));
  }, [isAdmin]);

  const handleOwnerChange = async (ownerId: string) => {
    setSavingOwner(true);
    try {
      const res = await api.patch<Device>(`/devices/${id}`, {
        owner_id: ownerId === '' ? null : ownerId,
      });
      setDevice(res.data);
      addToast('success', 'Device owner updated');
    } catch {
      addToast('error', 'Failed to update device owner');
    } finally {
      setSavingOwner(false);
    }
  };

  const handleAddTag = async () => {
    const tag = newTag.trim().toLowerCase().replace(/\s+/g, '-');
    if (!tag || !device) return;
    setSavingTag(true);
    try {
      const res = await api.post<Device>(`/devices/${id}/tags`, { tag });
      setDevice(res.data);
      setNewTag('');
    } catch {
      addToast('error', 'Failed to add tag');
    } finally {
      setSavingTag(false);
    }
  };

  const handleRemoveTag = async (tag: string) => {
    if (!device) return;
    try {
      const res = await api.delete<Device>(`/devices/${id}/tags/${encodeURIComponent(tag)}`);
      setDevice(res.data);
    } catch {
      addToast('error', 'Failed to remove tag');
    }
  };

  // poll GET /telemetry/{id}/latest every 5s and pass data[0] to SensorGrid
  // so operators see live readings without a page refresh.
  const { data: liveReadings } = useTelemetry(id, { limit: 1 }, 5000);

  if (loading) {
    return (
      <main className="p-6 max-w-7xl mx-auto">
        <LoadingSkeleton />
      </main>
    );
  }

  if (!device) {
    return (
      <main className="p-6 max-w-7xl mx-auto">
        {devErr && (
          <ErrorToast message={devErr} onDismiss={() => setDevErr(null)} />
        )}
        <p className="text-surface-400 dark:text-surface-600 text-sm">Device not found.</p>
      </main>
    );
  }

  const technicians = users.filter((u) => u.role === 'technician');

  return (
    <main className="p-6 max-w-7xl mx-auto space-y-6">
      {devErr && (
        <ErrorToast message={devErr} onDismiss={() => setDevErr(null)} />
      )}

      <div className="space-y-2">
        <Link href="/devices" className="text-xs font-medium text-surface-500 hover:text-surface-900 dark:text-surface-400 dark:hover:text-surface-100">← Devices</Link>
        <PageHeader
          title={device.name}
          description={`${device.location ?? 'No location'} · ${device.type ?? 'unknown node'}`}
          actions={
            <>
              <StatusBadge status={device.status as 'online' | 'offline' | 'warning' | 'fault'} />
              <a href={`${API_BASE_URL}/api/v1/telemetry/export?device_id=${id}`} download
                className="rounded-lg border border-surface-200 px-3 py-1.5 text-sm font-medium text-surface-700 hover:bg-surface-50 dark:border-surface-700 dark:text-surface-200 dark:hover:bg-surface-800">
                Export CSV
              </a>
            </>
          }
        />
      </div>

      <TelemetryChart deviceId={id} />

      <section aria-labelledby="latest-title" className="space-y-3">
        <h2 id="latest-title" className="text-sm font-semibold text-surface-900 dark:text-surface-50">Latest readings</h2>
        <SensorGrid reading={liveReadings[0] ?? null} />
      </section>

      <Card title="Alert history" description={`${alerts.length} alerts for this machine`} bodyClassName="divide-y divide-surface-200 dark:divide-surface-800">
        {alertErr ? (
          <ErrorToast message={alertErr} onDismiss={() => setAlertErr(null)} />
        ) : alertsLoading ? (
          <p className="px-4 py-6 text-sm text-surface-500 dark:text-surface-400">Loading alert history…</p>
        ) : alerts.length === 0 ? (
          <p className="px-4 py-6 text-sm text-surface-500 dark:text-surface-400">No alerts recorded for this machine.</p>
        ) : (
          alerts.map((alert) => (
            <div key={alert.id} className="flex flex-wrap items-center gap-x-4 gap-y-1 px-4 py-3 text-sm">
              <span className={`w-20 shrink-0 text-xs font-semibold ${ALERT_SEVERITY[alert.severity]}`}>
                {alert.severity}
              </span>
              <div className="min-w-0 flex-1">
                <p className="text-surface-800 dark:text-surface-200">{alert.message}</p>
                <p className="mt-0.5 text-xs text-surface-500">
                  {new Date(alert.triggered_at).toLocaleString('en-GB')} · {alert.resolved ? 'Resolved' : 'Active'}
                </p>
              </div>
            </div>
          ))
        )}
      </Card>

      <Card title="Details" bodyClassName="grid gap-6 p-4 md:grid-cols-2">
        <div>
          <p className="mb-1.5 text-xs font-medium text-surface-500 dark:text-surface-400">Assigned technician</p>
          {isAdmin ? (
            <select aria-label="Assigned technician" value={device.owner_id ?? ''} onChange={(e) => handleOwnerChange(e.target.value)} disabled={savingOwner}
              className="w-full max-w-xs rounded-lg border border-surface-200 bg-white px-3 py-1.5 text-sm text-surface-900 outline-none focus:ring-2 focus:ring-brand-500 disabled:opacity-60 dark:border-surface-700 dark:bg-surface-900 dark:text-surface-50">
              <option value="">Unassigned</option>
              {technicians.map((u) => (
                <option key={u.id} value={u.id}>{u.name ?? u.email}</option>
              ))}
            </select>
          ) : (
            <p className="text-sm text-surface-800 dark:text-surface-200">{technicians.find((u) => u.id === device.owner_id)?.name ?? 'Unassigned'}</p>
          )}
          <p className="mt-3 font-mono text-xs text-surface-500 dark:text-surface-400">ID {id}</p>
        </div>
        <div>
          <p className="mb-1.5 text-xs font-medium text-surface-500 dark:text-surface-400">Tags</p>
          <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-sm text-surface-800 dark:text-surface-200">
            {(device.tags ?? []).length === 0 && <span className="text-surface-500 dark:text-surface-400">No tags</span>}
            {(device.tags ?? []).map((tag) => (
              <span key={tag} className="inline-flex items-center gap-1">
                {tag}
                {isAdmin && (
                  <button type="button" onClick={() => handleRemoveTag(tag)} aria-label={`Remove tag ${tag}`}
                    className="text-surface-400 hover:text-critical-600">&times;</button>
                )}
              </span>
            ))}
          </div>
          {isAdmin && (
            <div className="mt-2 flex gap-2">
              <input type="text" placeholder="Add a tag" aria-label="New tag" value={newTag} onChange={(e) => setNewTag(e.target.value)}
                onKeyDown={(e) => { if (e.key === 'Enter') handleAddTag(); }}
                className="max-w-xs flex-1 rounded-lg border border-surface-200 bg-white px-3 py-1.5 text-sm text-surface-900 outline-none focus:ring-2 focus:ring-brand-500 dark:border-surface-700 dark:bg-surface-900 dark:text-surface-50" />
              <button type="button" onClick={handleAddTag} disabled={savingTag || !newTag.trim()}
                className="rounded-lg border border-surface-200 px-3 py-1.5 text-sm font-medium text-surface-700 hover:bg-surface-50 disabled:opacity-50 dark:border-surface-700 dark:text-surface-200 dark:hover:bg-surface-800">
                Add
              </button>
            </div>
          )}
        </div>
      </Card>
    </main>
  );
}
