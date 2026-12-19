import { CheckCircle2, ShieldAlert, Terminal, XCircle } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Drawer } from '@/components/ui/Drawer';
import { StatusBadge } from '@/components/ui/StatusBadge';
import type { DemoRemediationAction } from '@/data/demo';
import { formatTimestampUtc, riskLabel } from '@/lib/formatters';

export interface RemediationDetailDrawerProps {
  action: DemoRemediationAction | null;
  onClose: () => void;
  onRequestApprove: (item: DemoRemediationAction) => void;
  onRequestReject: (item: DemoRemediationAction) => void;
  onMarkCompleted: (item: DemoRemediationAction) => void;
}

export function statusVariantForApproval(
  status: DemoRemediationAction['approvalStatus'],
) {
  if (status === 'completed') return 'success' as const;
  if (status === 'approved') return 'info' as const;
  if (status === 'pending_approval') return 'warning' as const;
  return 'error' as const;
}

export function approvalLabel(status: DemoRemediationAction['approvalStatus']) {
  if (status === 'pending_approval') return 'Pending approval';
  if (status === 'approved') return 'Approved';
  if (status === 'completed') return 'Completed';
  if (status === 'failed') return 'Failed';
  return 'Rejected';
}

export function RemediationDetailDrawer({
  action,
  onClose,
  onRequestApprove,
  onRequestReject,
  onMarkCompleted,
}: RemediationDetailDrawerProps) {
  return (
    <Drawer
      open={action !== null}
      onClose={onClose}
      title={action ? `${action.deviceName} · ${action.associatedUpdateKb}` : ''}
      subtitle={action ? `Proposal ID: ${action.id} · Demo Simulation` : undefined}
      badge={
        action ? (
          <StatusBadge
            variant={statusVariantForApproval(action.approvalStatus)}
            label={approvalLabel(action.approvalStatus)}
            showDot
          />
        ) : undefined
      }
      footer={
        action ? (
          <div className="flex w-full flex-wrap items-center justify-between gap-3">
            <span className="text-[12px] text-text-muted">
              Local browser simulation only — no Intune command dispatched
            </span>
            <div className="flex flex-wrap items-center gap-2">
              {action.approvalStatus === 'pending_approval' ? (
                <>
                  <Button
                    variant="danger"
                    size="sm"
                    icon={<XCircle className="h-3.5 w-3.5" aria-hidden="true" />}
                    onClick={() => onRequestReject(action)}
                  >
                    Reject
                  </Button>
                  <Button
                    variant="primary"
                    size="sm"
                    icon={<CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" />}
                    onClick={() => onRequestApprove(action)}
                  >
                    Approve (Demo)
                  </Button>
                </>
              ) : null}
              {action.approvalStatus === 'approved' ? (
                <Button
                  variant="primary"
                  size="sm"
                  icon={<CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" />}
                  onClick={() => onMarkCompleted(action)}
                >
                  Mark Completed (Demo)
                </Button>
              ) : null}
              <Button variant="secondary" size="sm" onClick={onClose}>
                Close
              </Button>
            </div>
          </div>
        ) : undefined
      }
    >
      {action ? (
        <div className="space-y-5">
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div className="rounded-md border border-border bg-raised-surface p-3">
              <p className="text-[11px] font-semibold uppercase tracking-[0.4px] text-text-muted">
                Risk Severity
              </p>
              <div className="mt-1.5">
                <StatusBadge
                  variant={
                    action.riskLevel === 'high'
                      ? 'error'
                      : action.riskLevel === 'medium'
                        ? 'warning'
                        : 'success'
                  }
                  label={riskLabel(action.riskLevel)}
                  showDot
                />
              </div>
            </div>

            <div className="rounded-md border border-border bg-raised-surface p-3">
              <p className="text-[11px] font-semibold uppercase tracking-[0.4px] text-text-muted">
                Created Timestamp
              </p>
              <p className="mt-1.5 font-mono text-[13px] text-text-primary">
                {formatTimestampUtc(action.createdAt)}
              </p>
            </div>
          </div>

          <section className="rounded-lg border border-border bg-raised-surface/50 p-4">
            <h3 className="mb-1 text-[13px] font-semibold uppercase tracking-[0.4px] text-text-muted">
              Update & Failure Diagnosis
            </h3>
            <p className="text-[14px] font-medium text-text-primary">
              {action.associatedUpdateTitle}
            </p>
            <p className="mt-1.5 text-[13px] leading-[1.5] text-error-rust">
              {action.failureReason}
            </p>
          </section>

          <section className="rounded-lg border border-border bg-raised-surface/50 p-4">
            <div className="mb-2 flex items-center gap-2">
              <ShieldAlert className="h-4 w-4 text-accent-forest" aria-hidden="true" />
              <h3 className="text-[14px] font-semibold text-text-primary">
                Recommended Action
              </h3>
            </div>
            <p className="text-[13px] leading-[1.5] text-text-primary">
              {action.recommendedAction}
            </p>
            <div className="mt-3 rounded-md border border-border bg-canvas p-3">
              <div className="mb-1.5 flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-[0.4px] text-text-muted">
                <Terminal className="h-3.5 w-3.5" aria-hidden="true" />
                Illustrative PowerShell Preview (Not Executed)
              </div>
              <pre className="whitespace-pre-wrap break-all font-mono text-[12px] leading-[1.5] text-accent-forest">
                {action.scriptPreview}
              </pre>
            </div>
          </section>

          <section className="rounded-lg border border-border bg-raised-surface/50 p-4">
            <h3 className="mb-1 text-[13px] font-semibold uppercase tracking-[0.4px] text-text-muted">
              Mandatory Post-Remediation Verification Plan
            </h3>
            <p className="text-[13px] leading-[1.5] text-text-primary">
              {action.verificationStep}
            </p>
          </section>

          {action.reviewedBy ? (
            <section className="rounded-lg border border-border bg-raised-surface/50 p-4">
              <h3 className="mb-2 text-[13px] font-semibold uppercase tracking-[0.4px] text-text-muted">
                Review & Simulation History
              </h3>
              <dl className="grid grid-cols-1 gap-2 text-[13px] sm:grid-cols-2">
                <div>
                  <dt className="text-text-muted">Reviewed By</dt>
                  <dd className="text-text-primary">{action.reviewedBy}</dd>
                </div>
                <div>
                  <dt className="text-text-muted">Reviewed At</dt>
                  <dd className="font-mono text-text-primary">
                    {action.reviewedAt ? formatTimestampUtc(action.reviewedAt) : '—'}
                  </dd>
                </div>
              </dl>
              {action.decisionNote ? (
                <p className="mt-2 text-[13px] text-text-muted">
                  Note: {action.decisionNote}
                </p>
              ) : null}
            </section>
          ) : null}
        </div>
      ) : null}
    </Drawer>
  );
}
