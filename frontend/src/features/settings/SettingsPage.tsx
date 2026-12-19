import { useState, type FormEvent } from 'react';
import { RotateCcw, Save } from 'lucide-react';
import { useDemoContext } from '@/app/DemoContext';
import { PageContainer } from '@/components/layout/PageContainer';
import { PageHeading } from '@/components/layout/PageHeading';
import { Button } from '@/components/ui/Button';
import { DemoBanner } from '@/components/ui/DemoBanner';
import { SectionHeading } from '@/components/ui/SectionHeading';
import { StatusBadge } from '@/components/ui/StatusBadge';
import type { DemoWorkspaceSettings, TimeRangeFilter } from '@/data/demo';
import { useBackendHealth } from '@/hooks/useBackendHealth';

export interface SettingsPageProps {}

export function SettingsPage(_props: SettingsPageProps) {
  const { settings, updateSettings, resetDemoState } = useDemoContext();
  const { data: health, isPending, isFetching, isError } = useBackendHealth();

  const [draft, setDraft] = useState<DemoWorkspaceSettings>(() => ({
    ...settings,
  }));

  const backendBadge = isError
    ? { variant: 'neutral' as const, label: 'API: Offline' }
    : health?.status === 'ok'
      ? { variant: 'success' as const, label: 'API: Connected' }
      : health?.status === 'degraded'
        ? { variant: 'warning' as const, label: 'API: Degraded' }
        : isPending || isFetching
          ? { variant: 'info' as const, label: 'API: Checking' }
          : { variant: 'neutral' as const, label: 'API: Offline' };

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    updateSettings(draft);
  }

  function handleResetAll() {
    resetDemoState();
    setDraft((prev) => ({
      ...prev,
      workspaceName: 'PatchOps Enterprise Demo Workspace',
      syncIntervalMinutes: 60,
      defaultTimeRange: '30d',
      tablePageSize: 8,
      compactTableDensity: false,
      highRiskAlertThreshold: 70,
      notifyOnFailedPatch: true,
      requireConfirmationForApproval: true,
    }));
  }

  return (
    <PageContainer>
      <PageHeading
        eyebrow="Configuration · Workspace Governance"
        title="Settings"
        description="Workspace display defaults, demonstration data source preferences, alert thresholds, and application diagnostics."
        badge={<StatusBadge variant="info" label="Demo Preferences" showDot />}
        actions={
          <Button
            variant="secondary"
            size="sm"
            onClick={handleResetAll}
            icon={<RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />}
          >
            Reset Demo Defaults
          </Button>
        }
      />

      <div className="space-y-6">
        <DemoBanner
          title="Local demonstration settings — no credentials stored in browser"
          description="Changes saved below update local UI behavior (such as default time range, table page size, and confirmation prompts) without exposing backend URLs or tenant secrets."
          badgeLabel="DEMO MODE"
        />

        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <section className="rounded-lg border border-border bg-surface p-5">
              <SectionHeading
                title="Workspace Configuration"
                description="Identity and active operating mode for this presentation workspace."
                className="mb-4"
              />

              <div className="space-y-4">
                <div className="space-y-1.5">
                  <label
                    htmlFor="workspace-name"
                    className="block text-[13px] font-medium text-text-primary"
                  >
                    Workspace Display Name
                  </label>
                  <input
                    id="workspace-name"
                    type="text"
                    value={draft.workspaceName}
                    onChange={(e) =>
                      setDraft((prev) => ({
                        ...prev,
                        workspaceName: e.target.value,
                      }))
                    }
                    className="h-9 w-full rounded-md border border-border bg-raised-surface px-3 text-[13px] text-text-primary focus:border-accent-forest"
                  />
                </div>

                <div className="space-y-1.5">
                  <label
                    htmlFor="environment-label"
                    className="block text-[13px] font-medium text-text-primary"
                  >
                    Environment Label
                  </label>
                  <input
                    id="environment-label"
                    type="text"
                    readOnly
                    value={draft.environmentLabel}
                    className="h-9 w-full cursor-not-allowed rounded-md border border-border bg-raised-surface/60 px-3 text-[13px] text-text-muted"
                  />
                </div>
              </div>
            </section>

            <section className="rounded-lg border border-border bg-surface p-5">
              <SectionHeading
                title="Data Source Preferences"
                description="Configure presentation dataset mode and planned sync cadence."
                className="mb-4"
              />

              <div className="space-y-4">
                <div className="flex items-center justify-between rounded-md border border-border bg-raised-surface px-3.5 py-2.5">
                  <div>
                    <p className="text-[13px] font-medium text-text-primary">
                      Active Telemetry Source
                    </p>
                    <p className="text-[12px] text-text-muted">
                      Deterministic 24-endpoint demo dataset (Microsoft Intune not connected)
                    </p>
                  </div>
                  <StatusBadge variant="info" label="Demo Dataset" showDot />
                </div>

                <div className="space-y-1.5">
                  <label
                    htmlFor="sync-interval"
                    className="block text-[13px] font-medium text-text-primary"
                  >
                    Planned Intune Sync Cadence (Placeholder)
                  </label>
                  <select
                    id="sync-interval"
                    value={draft.syncIntervalMinutes}
                    onChange={(e) =>
                      setDraft((prev) => ({
                        ...prev,
                        syncIntervalMinutes: Number(e.target.value) as 30 | 60 | 240,
                      }))
                    }
                    className="h-9 w-full rounded-md border border-border bg-raised-surface px-3 text-[13px] text-text-primary focus:border-accent-forest"
                  >
                    <option value={30}>Every 30 minutes</option>
                    <option value={60}>Every 60 minutes (Default)</option>
                    <option value={240}>Every 4 hours</option>
                  </select>
                </div>
              </div>
            </section>

            <section className="rounded-lg border border-border bg-surface p-5">
              <SectionHeading
                title="Display Preferences"
                description="Customize default chart windows and data-table density across screens."
                className="mb-4"
              />

              <div className="space-y-4">
                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                  <div className="space-y-1.5">
                    <label
                      htmlFor="default-range"
                      className="block text-[13px] font-medium text-text-primary"
                    >
                      Default Chart Window
                    </label>
                    <select
                      id="default-range"
                      value={draft.defaultTimeRange}
                      onChange={(e) =>
                        setDraft((prev) => ({
                          ...prev,
                          defaultTimeRange: e.target.value as TimeRangeFilter,
                        }))
                      }
                      className="h-9 w-full rounded-md border border-border bg-raised-surface px-3 text-[13px] text-text-primary focus:border-accent-forest"
                    >
                      <option value="7d">Last 7 days (7D)</option>
                      <option value="30d">Last 30 days (30D)</option>
                      <option value="90d">Last 90 days (90D)</option>
                    </select>
                  </div>

                  <div className="space-y-1.5">
                    <label
                      htmlFor="table-page-size"
                      className="block text-[13px] font-medium text-text-primary"
                    >
                      Inventory Rows Per Page
                    </label>
                    <select
                      id="table-page-size"
                      value={draft.tablePageSize}
                      onChange={(e) =>
                        setDraft((prev) => ({
                          ...prev,
                          tablePageSize: Number(e.target.value) as 8 | 10 | 15,
                        }))
                      }
                      className="h-9 w-full rounded-md border border-border bg-raised-surface px-3 text-[13px] text-text-primary focus:border-accent-forest"
                    >
                      <option value={8}>8 rows</option>
                      <option value={10}>10 rows</option>
                      <option value={15}>15 rows</option>
                    </select>
                  </div>
                </div>

                <label className="flex cursor-pointer items-center justify-between rounded-md border border-border bg-raised-surface px-3.5 py-2.5">
                  <div>
                    <span className="block text-[13px] font-medium text-text-primary">
                      Compact Table Row Density
                    </span>
                    <span className="block text-[12px] text-text-muted">
                      Reduces vertical row height in Device Inventory tables
                    </span>
                  </div>
                  <input
                    type="checkbox"
                    checked={draft.compactTableDensity}
                    onChange={(e) =>
                      setDraft((prev) => ({
                        ...prev,
                        compactTableDensity: e.target.checked,
                      }))
                    }
                    className="h-4 w-4 accent-accent-forest"
                  />
                </label>
              </div>
            </section>

            <section className="rounded-lg border border-border bg-surface p-5">
              <SectionHeading
                title="Notification & Governance Preferences"
                description="Control illustrative alert thresholds and approval guardrails."
                className="mb-4"
              />

              <div className="space-y-4">
                <div className="space-y-1.5">
                  <div className="flex items-center justify-between text-[13px]">
                    <label
                      htmlFor="risk-threshold"
                      className="font-medium text-text-primary"
                    >
                      High-Risk Alert Threshold (Illustrative)
                    </label>
                    <span className="font-mono font-semibold text-accent-forest">
                      {draft.highRiskAlertThreshold}%
                    </span>
                  </div>
                  <input
                    id="risk-threshold"
                    type="range"
                    min={50}
                    max={90}
                    step={5}
                    value={draft.highRiskAlertThreshold}
                    onChange={(e) =>
                      setDraft((prev) => ({
                        ...prev,
                        highRiskAlertThreshold: Number(e.target.value),
                      }))
                    }
                    className="w-full accent-accent-forest"
                  />
                </div>

                <label className="flex cursor-pointer items-center justify-between rounded-md border border-border bg-raised-surface px-3.5 py-2.5">
                  <div>
                    <span className="block text-[13px] font-medium text-text-primary">
                      Alert on Failed Patch Installs
                    </span>
                    <span className="block text-[12px] text-text-muted">
                      Surface failure events in the header notification menu
                    </span>
                  </div>
                  <input
                    type="checkbox"
                    checked={draft.notifyOnFailedPatch}
                    onChange={(e) =>
                      setDraft((prev) => ({
                        ...prev,
                        notifyOnFailedPatch: e.target.checked,
                      }))
                    }
                    className="h-4 w-4 accent-accent-forest"
                  />
                </label>

                <label className="flex cursor-pointer items-center justify-between rounded-md border border-border bg-raised-surface px-3.5 py-2.5">
                  <div>
                    <span className="block text-[13px] font-medium text-text-primary">
                      Require Confirmation Before Approval
                    </span>
                    <span className="block text-[12px] text-text-muted">
                      Show confirmation dialog before approving remediation proposals
                    </span>
                  </div>
                  <input
                    type="checkbox"
                    checked={draft.requireConfirmationForApproval}
                    onChange={(e) =>
                      setDraft((prev) => ({
                        ...prev,
                        requireConfirmationForApproval: e.target.checked,
                      }))
                    }
                    className="h-4 w-4 accent-accent-forest"
                  />
                </label>
              </div>
            </section>
          </div>

          <div className="flex flex-col justify-between gap-4 rounded-lg border border-border bg-surface p-5 sm:flex-row sm:items-center">
            <div className="space-y-1">
              <div className="flex flex-wrap items-center gap-2">
                <h3 className="text-[14px] font-semibold text-text-primary">
                  Application Information
                </h3>
                <StatusBadge
                  variant={backendBadge.variant}
                  label={backendBadge.label}
                  showDot
                />
              </div>
              <p className="font-mono text-[12px] text-text-muted">
                {health?.service ?? 'patchops-web'} · Version {health?.version ?? '0.1.0'} · Database:{' '}
                {health?.database ?? 'offline / unqueried'}
              </p>
            </div>

            <Button
              type="submit"
              variant="primary"
              icon={<Save className="h-4 w-4" aria-hidden="true" />}
            >
              Save Demo Preferences
            </Button>
          </div>
        </form>
      </div>
    </PageContainer>
  );
}
