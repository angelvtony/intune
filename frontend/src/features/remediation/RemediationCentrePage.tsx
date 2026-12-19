import { useMemo, useState } from 'react';
import {
  CheckCircle2,
  Eye,
  RotateCcw,
  Search,
  ShieldAlert,
  XCircle,
} from 'lucide-react';
import { useDemoContext } from '@/app/DemoContext';
import { PageContainer } from '@/components/layout/PageContainer';
import { PageHeading } from '@/components/layout/PageHeading';
import { Button } from '@/components/ui/Button';
import { ConfirmDialog } from '@/components/ui/ConfirmDialog';
import { DemoBanner } from '@/components/ui/DemoBanner';
import { KpiCard } from '@/components/ui/KpiCard';
import { StatusBadge } from '@/components/ui/StatusBadge';
import type {
  DemoRemediationAction,
  RemediationApprovalStatus,
} from '@/data/demo';
import {
  approvalLabel,
  RemediationDetailDrawer,
  statusVariantForApproval,
} from '@/features/remediation/RemediationDetailDrawer';
import { useDemoFleetSummary } from '@/hooks/useDemoData';
import { cn } from '@/lib/cn';
import { formatTimestampUtc, riskLabel } from '@/lib/formatters';

export interface RemediationCentrePageProps {}

type RemediationTab = 'all' | RemediationApprovalStatus;

export function RemediationCentrePage(_props: RemediationCentrePageProps) {
  const {
    settings,
    approveRemediation,
    rejectRemediation,
    markRemediationCompleted,
    resetDemoState,
  } = useDemoContext();
  const { metrics, remediations } = useDemoFleetSummary();

  const [activeTab, setActiveTab] = useState<RemediationTab>('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [inspectedItem, setInspectedItem] =
    useState<DemoRemediationAction | null>(null);
  const [confirmState, setConfirmState] = useState<{
    mode: 'approve' | 'reject';
    item: DemoRemediationAction;
  } | null>(null);

  const tabs: readonly { id: RemediationTab; label: string; count: number }[] = [
    { id: 'all', label: 'All Actions', count: remediations.length },
    { id: 'pending_approval', label: 'Pending Approvals', count: metrics.pendingRemediations },
    { id: 'approved', label: 'Approved', count: metrics.approvedRemediations },
    { id: 'completed', label: 'Completed', count: metrics.completedRemediations },
    { id: 'failed', label: 'Failed', count: metrics.failedRemediations },
    { id: 'rejected', label: 'Rejected', count: metrics.rejectedRemediations },
  ];

  const filteredItems = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return remediations.filter((item) => {
      if (activeTab !== 'all' && item.approvalStatus !== activeTab) return false;
      if (!q) return true;
      return (
        item.deviceName.toLowerCase().includes(q) ||
        item.associatedUpdateKb.toLowerCase().includes(q) ||
        item.failureReason.toLowerCase().includes(q) ||
        item.recommendedAction.toLowerCase().includes(q)
      );
    });
  }, [remediations, activeTab, searchQuery]);

  // Keep drawer synced with latest live demo state when actions occur
  const activeDrawerItem = inspectedItem
    ? remediations.find((item) => item.id === inspectedItem.id) ?? null
    : null;

  function triggerApprove(item: DemoRemediationAction) {
    if (settings.requireConfirmationForApproval) {
      setConfirmState({ mode: 'approve', item });
    } else {
      approveRemediation(item.id);
    }
  }

  function triggerReject(item: DemoRemediationAction) {
    setConfirmState({ mode: 'reject', item });
  }

  return (
    <PageContainer>
      <PageHeading
        eyebrow="Operations · Controlled Remediation Simulation"
        title="Remediation Centre"
        description="Human-reviewed remediation proposals, approval queue, verification steps, and local demo execution history."
        badge={<StatusBadge variant="warning" label="Demo Simulation Mode" showDot />}
        actions={
          <Button
            variant="secondary"
            size="sm"
            onClick={resetDemoState}
            icon={<RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />}
          >
            Reset Demo Queue
          </Button>
        }
      />

      <div className="space-y-6">
        <DemoBanner
          variant="warning"
          badgeLabel="LOCAL SIMULATION"
          title="Simulated approval workflow — no device commands are sent to Microsoft Intune"
          description="Approving, rejecting, or completing actions updates local browser demo state and appends simulated entries to Audit Centre for demonstration purposes."
        />

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
          <KpiCard
            label="Pending Approvals"
            value={metrics.pendingRemediations}
            trendText="Awaiting review"
            trendDirection="neutral"
            valueClassName="text-warning-amber"
          />
          <KpiCard
            label="Approved (Ready)"
            value={metrics.approvedRemediations}
            trendText="Ready to complete in demo"
            trendDirection="positive"
            valueClassName="text-info-blue"
          />
          <KpiCard
            label="Completed"
            value={metrics.completedRemediations}
            trendText="Verified in demo"
            trendDirection="positive"
            valueClassName="text-accent-forest"
          />
          <KpiCard
            label="Failed"
            value={metrics.failedRemediations}
            trendText="Historical demo failures"
            trendDirection="negative"
            valueClassName="text-error-rust"
          />
          <KpiCard
            label="Rejected"
            value={metrics.rejectedRemediations}
            trendText="Declined by operator"
            trendDirection="neutral"
          />
        </div>

        <section className="overflow-hidden rounded-lg border border-border bg-surface">
          <div className="flex flex-col gap-3 border-b border-border px-4 py-3 xl:flex-row xl:items-center xl:justify-between">
            <div className="flex flex-wrap items-center gap-1.5" role="tablist">
              {tabs.map((tab) => (
                <button
                  key={tab.id}
                  type="button"
                  role="tab"
                  aria-selected={activeTab === tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={cn(
                    'inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-[12px] font-medium transition-colors',
                    activeTab === tab.id
                      ? 'bg-accent-forest/15 text-accent-forest'
                      : 'text-text-muted hover:bg-text-primary/6 hover:text-text-primary',
                  )}
                >
                  <span>{tab.label}</span>
                  <span className="rounded bg-raised-surface px-1.5 py-0.5 font-mono text-[11px]">
                    {tab.count}
                  </span>
                </button>
              ))}
            </div>

            <div className="relative w-full xl:w-64">
              <Search
                className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-text-muted"
                aria-hidden="true"
              />
              <input
                type="search"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search device, KB, or action..."
                aria-label="Search remediation actions"
                className="h-9 w-full rounded-md border border-border bg-raised-surface pl-9 pr-3 text-[13px] text-text-primary placeholder:text-text-muted focus:border-accent-forest"
              />
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-[13px]">
              <thead className="border-b border-border bg-raised-surface text-[11px] font-semibold uppercase text-text-muted">
                <tr>
                  <th className="px-2.5 py-2.5">Device</th>
                  <th className="px-2.5 py-2.5">Associated Update</th>
                  <th className="px-2.5 py-2.5">Failure Reason</th>
                  <th className="px-2.5 py-2.5">Recommended Action</th>
                  <th className="px-2.5 py-2.5">Risk</th>
                  <th className="px-2.5 py-2.5">Approval Status</th>
                  <th className="px-2.5 py-2.5">Created Date</th>
                  <th className="px-2.5 py-2.5 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {filteredItems.length === 0 ? (
                  <tr>
                    <td
                      colSpan={8}
                      className="px-4 py-10 text-center text-text-muted"
                    >
                      <div className="flex flex-col items-center gap-2">
                        <ShieldAlert className="h-6 w-6 text-text-muted" aria-hidden="true" />
                        <span>No remediation actions match the current filter.</span>
                      </div>
                    </td>
                  </tr>
                ) : (
                  filteredItems.map((item) => (
                    <tr
                      key={item.id}
                      className="transition-colors hover:bg-text-primary/3"
                    >
                      <td className="whitespace-nowrap px-2.5 py-3 align-top font-mono font-medium text-text-primary">
                        {item.deviceName}
                      </td>
                      <td className="px-2.5 py-3 align-top">
                        <span className="font-mono text-text-primary">
                          {item.associatedUpdateKb}
                        </span>
                        <div className="max-w-[140px] truncate text-[12px] text-text-muted">
                          {item.associatedUpdateTitle}
                        </div>
                      </td>
                      <td className="max-w-[170px] px-2.5 py-3 align-top text-text-muted">
                        {item.failureReason}
                      </td>
                      <td className="max-w-[175px] px-2.5 py-3 align-top text-text-primary">
                        {item.recommendedAction}
                      </td>
                      <td className="whitespace-nowrap px-2.5 py-3 align-top">
                        <StatusBadge
                          variant={
                            item.riskLevel === 'high'
                              ? 'error'
                              : item.riskLevel === 'medium'
                                ? 'warning'
                                : 'success'
                          }
                          label={riskLabel(item.riskLevel)}
                          showDot
                        />
                      </td>
                      <td className="whitespace-nowrap px-2.5 py-3 align-top">
                        <StatusBadge
                          variant={statusVariantForApproval(item.approvalStatus)}
                          label={approvalLabel(item.approvalStatus)}
                          showDot
                        />
                      </td>
                      <td className="whitespace-nowrap px-2.5 py-3 align-top font-mono text-[11px] text-text-muted">
                        {formatTimestampUtc(item.createdAt).replace(' UTC', '')}
                      </td>
                      <td className="whitespace-nowrap px-2.5 py-3 align-top text-right">
                        <div className="inline-flex flex-wrap items-center justify-end gap-1.5">
                          <Button
                            variant="secondary"
                            size="sm"
                            icon={<Eye className="h-3.5 w-3.5" aria-hidden="true" />}
                            onClick={() => setInspectedItem(item)}
                          >
                            View
                          </Button>
                          {item.approvalStatus === 'pending_approval' ? (
                            <>
                              <Button
                                variant="primary"
                                size="sm"
                                icon={<CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" />}
                                onClick={() => triggerApprove(item)}
                              >
                                Approve
                              </Button>
                              <Button
                                variant="danger"
                                size="sm"
                                icon={<XCircle className="h-3.5 w-3.5" aria-hidden="true" />}
                                onClick={() => triggerReject(item)}
                              >
                                Reject
                              </Button>
                            </>
                          ) : null}
                          {item.approvalStatus === 'approved' ? (
                            <Button
                              variant="primary"
                              size="sm"
                              icon={<CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" />}
                              onClick={() => markRemediationCompleted(item.id)}
                            >
                              Complete (Demo)
                            </Button>
                          ) : null}
                        </div>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>
      </div>

      <RemediationDetailDrawer
        action={activeDrawerItem}
        onClose={() => setInspectedItem(null)}
        onRequestApprove={triggerApprove}
        onRequestReject={triggerReject}
        onMarkCompleted={(item) => markRemediationCompleted(item.id)}
      />

      <ConfirmDialog
        open={confirmState !== null}
        title={
          confirmState?.mode === 'approve'
            ? `Approve simulated remediation for ${confirmState.item.deviceName}?`
            : `Reject remediation for ${confirmState?.item.deviceName ?? ''}?`
        }
        description={
          confirmState?.mode === 'approve'
            ? `This moves proposal ${confirmState.item.id} (${confirmState.item.associatedUpdateKb}) to Approved in local demo mode. No live Microsoft Intune command will execute.`
            : `This marks proposal ${confirmState?.item.id ?? ''} as Rejected in local demo state and records a simulated audit event.`
        }
        confirmLabel={
          confirmState?.mode === 'approve'
            ? 'Approve (Demo Mode)'
            : 'Reject (Demo Mode)'
        }
        confirmVariant={confirmState?.mode === 'reject' ? 'danger' : 'primary'}
        showNoteInput
        onCancel={() => setConfirmState(null)}
        onConfirm={(note) => {
          if (!confirmState) return;
          if (confirmState.mode === 'approve') {
            approveRemediation(confirmState.item.id, note);
          } else {
            rejectRemediation(confirmState.item.id, note);
          }
          setConfirmState(null);
        }}
      />
    </PageContainer>
  );
}
