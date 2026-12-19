import { HardDrive, RefreshCw, ShieldAlert } from 'lucide-react';
import { ShapBarChart } from '@/components/charts/ShapBarChart';
import { Drawer } from '@/components/ui/Drawer';
import { LinkButton } from '@/components/ui/LinkButton';
import { StatusBadge } from '@/components/ui/StatusBadge';
import {
  getDevicePatchHistory,
  getPredictionForDevice,
  type DemoDevice,
} from '@/data/demo';
import {
  complianceLabel,
  formatTimestampUtc,
  healthLabel,
  riskLabel,
} from '@/lib/formatters';

export interface DeviceDetailDrawerProps {
  device: DemoDevice | null;
  onClose: () => void;
}

export function DeviceDetailDrawer({
  device,
  onClose,
}: DeviceDetailDrawerProps) {
  const patchHistory = device ? getDevicePatchHistory(device.deviceId) : [];
  const prediction = device ? getPredictionForDevice(device.deviceId) : undefined;

  return (
    <Drawer
      open={device !== null}
      onClose={onClose}
      title={device?.deviceName ?? ''}
      subtitle={device ? `Intune ID: ${device.deviceId}` : undefined}
      badge={
        device ? (
          <StatusBadge
            variant={
              device.riskLevel === 'high'
                ? 'error'
                : device.riskLevel === 'medium'
                  ? 'warning'
                  : 'success'
            }
            label={riskLabel(device.riskLevel)}
            showDot
          />
        ) : undefined
      }
      footer={
        <div className="flex w-full items-center justify-between gap-3">
          <span className="text-[12px] text-text-muted">
            Deterministic demonstration telemetry record
          </span>
          <LinkButton to="/remediation" variant="secondary" onClick={onClose}>
            View Remediation Queue
          </LinkButton>
        </div>
      }
    >
      {device ? (
        <div className="space-y-6">
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
            <div className="rounded-md border border-border bg-raised-surface p-3">
              <p className="text-[11px] font-semibold uppercase tracking-[0.4px] text-text-muted">
                Compliance
              </p>
              <div className="mt-1.5">
                <StatusBadge
                  variant={
                    device.patchCompliance === 'compliant'
                      ? 'success'
                      : device.patchCompliance === 'non_compliant'
                        ? 'error'
                        : 'info'
                  }
                  label={complianceLabel(device.patchCompliance)}
                  showDot
                />
              </div>
            </div>

            <div className="rounded-md border border-border bg-raised-surface p-3">
              <p className="text-[11px] font-semibold uppercase tracking-[0.4px] text-text-muted">
                Health State
              </p>
              <div className="mt-1.5">
                <StatusBadge
                  variant={
                    device.healthStatus === 'healthy'
                      ? 'success'
                      : device.healthStatus === 'degraded'
                        ? 'warning'
                        : 'error'
                  }
                  label={healthLabel(device.healthStatus)}
                  showDot
                />
              </div>
            </div>

            <div className="col-span-2 rounded-md border border-border bg-raised-surface p-3 sm:col-span-1">
              <p className="text-[11px] font-semibold uppercase tracking-[0.4px] text-text-muted">
                Illustrative Score
              </p>
              <p className="mt-1 font-mono text-[18px] font-bold text-text-primary">
                {device.illustrativeRiskScore}%
              </p>
            </div>
          </div>

          <section className="rounded-lg border border-border bg-raised-surface/50 p-4">
            <h3 className="mb-3 text-[13px] font-semibold uppercase tracking-[0.4px] text-text-muted">
              Endpoint Posture
            </h3>
            <dl className="grid grid-cols-1 gap-3 text-[13px] sm:grid-cols-2">
              <div>
                <dt className="text-text-muted">Operating System</dt>
                <dd className="font-medium text-text-primary">
                  {device.operatingSystem} ({device.osVersion})
                </dd>
              </div>
              <div>
                <dt className="text-text-muted">OS Build</dt>
                <dd className="font-mono text-text-primary">{device.osBuild}</dd>
              </div>
              <div>
                <dt className="text-text-muted">Serial Number</dt>
                <dd className="font-mono text-text-primary">
                  {device.serialNumber}
                </dd>
              </div>
              <div>
                <dt className="text-text-muted">Entra Device ID</dt>
                <dd className="truncate font-mono text-text-primary">
                  {device.entraDeviceId}
                </dd>
              </div>
              <div>
                <dt className="text-text-muted">Update Ring</dt>
                <dd className="text-text-primary">{device.updateRing}</dd>
              </div>
              <div>
                <dt className="text-text-muted">Last Check-In</dt>
                <dd className="font-mono text-text-primary">
                  {formatTimestampUtc(device.lastCheckIn)}
                </dd>
              </div>
              <div className="flex items-center gap-2">
                <HardDrive className="h-4 w-4 text-text-muted" aria-hidden="true" />
                <span className="text-text-muted">Free Disk:</span>
                <span className="font-mono text-text-primary">
                  {device.freeDiskGb.toFixed(1)} GB
                </span>
              </div>
              <div className="flex items-center gap-2">
                <RefreshCw className="h-4 w-4 text-text-muted" aria-hidden="true" />
                <span className="text-text-muted">Pending Reboot:</span>
                <span className="font-mono text-text-primary">
                  {device.pendingReboot ? `Yes (${device.uptimeDays}d uptime)` : 'No'}
                </span>
              </div>
            </dl>
          </section>

          {prediction ? (
            <section className="rounded-lg border border-border bg-raised-surface/50 p-4">
              <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <ShieldAlert
                    className="h-4 w-4 text-warning-amber"
                    aria-hidden="true"
                  />
                  <h3 className="text-[14px] font-semibold text-text-primary">
                    Illustrative Risk Assessment ({prediction.targetKb})
                  </h3>
                </div>
                <StatusBadge variant="info" label="Illustrative Demo Score" />
              </div>
              <p className="mb-3 text-[13px] leading-[1.45] text-text-muted">
                {prediction.summaryReason}
              </p>
              <div className="h-[190px] w-full">
                <ShapBarChart data={prediction.topFactors} />
              </div>
            </section>
          ) : null}

          <section className="space-y-3">
            <h3 className="text-[14px] font-semibold text-text-primary">
              Patch History & Recent Activity ({patchHistory.length})
            </h3>
            {patchHistory.length === 0 ? (
              <p className="rounded-md border border-border bg-raised-surface/40 p-4 text-[13px] text-text-muted">
                No individual KB events recorded in the demonstration window.
              </p>
            ) : (
              <div className="overflow-hidden rounded-lg border border-border">
                <table className="w-full text-left text-[13px]">
                  <thead className="border-b border-border bg-raised-surface text-[11px] font-semibold uppercase text-text-muted">
                    <tr>
                      <th className="px-3 py-2.5">KB</th>
                      <th className="px-3 py-2.5">Outcome</th>
                      <th className="px-3 py-2.5">Error / Timestamp</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border bg-surface">
                    {patchHistory.map((rec) => (
                      <tr key={rec.id}>
                        <td className="px-3 py-2.5 align-top">
                          <div className="font-mono text-text-primary">
                            {rec.kbNumber}
                          </div>
                          <div className="text-[12px] text-text-muted">
                            {rec.updateTitle}
                          </div>
                        </td>
                        <td className="px-3 py-2.5 align-top">
                          <StatusBadge
                            variant={
                              rec.outcome === 'installed'
                                ? 'success'
                                : rec.outcome === 'pending'
                                  ? 'info'
                                  : 'error'
                            }
                            label={rec.outcome}
                            showDot
                          />
                        </td>
                        <td className="px-3 py-2.5 align-top">
                          {rec.errorCode ? (
                            <p className="font-mono text-[12px] text-error-rust">
                              {rec.errorCode}
                            </p>
                          ) : null}
                          {rec.failureReason ? (
                            <p className="mt-0.5 text-[12px] text-text-muted">
                              {rec.failureReason}
                            </p>
                          ) : null}
                          <p className="mt-0.5 font-mono text-[11px] text-text-muted">
                            {formatTimestampUtc(rec.timestamp)}
                          </p>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </div>
      ) : null}
    </Drawer>
  );
}
