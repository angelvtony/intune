import { ArrowRight, Layers, Plug, ShieldCheck } from 'lucide-react';
import { EmptyState } from '@/components/feedback/EmptyState';
import { PageContainer } from '@/components/layout/PageContainer';
import { PageHeading } from '@/components/layout/PageHeading';
import { LinkButton } from '@/components/ui/LinkButton';
import { SectionHeading } from '@/components/ui/SectionHeading';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { useBackendHealth } from '@/hooks/useBackendHealth';

export interface FleetOverviewPageProps {}

const WORKSPACE_PREREQUISITES = [
  {
    step: '01',
    title: 'Microsoft Intune & Graph API Integration',
    description:
      'Connect a Microsoft Entra ID application registration to authorize device inventory and Windows Update compliance telemetry reads.',
    status: 'Not connected',
    variant: 'error' as const,
  },
  {
    step: '02',
    title: 'Device Inventory & Patch Telemetry Sync',
    description:
      'Initial synchronization populates managed Windows endpoints, OS build levels, KB deployment states, and historical update outcomes.',
    status: 'Awaiting integration',
    variant: 'neutral' as const,
  },
  {
    step: '03',
    title: 'Predictive Scoring & Controlled Remediation',
    description:
      'Once telemetry is available, failure probability models, SHAP explanations, and approval-gated remediation workflows activate here.',
    status: 'Inactive',
    variant: 'neutral' as const,
  },
] as const;

export function FleetOverviewPage(_props: FleetOverviewPageProps) {
  const { data: health, isPending, isFetching, isError } = useBackendHealth();

  const backendBadge = isError
    ? { variant: 'neutral' as const, label: 'API: Offline' }
    : health?.status === 'ok'
      ? { variant: 'success' as const, label: 'API: Connected' }
      : health?.status === 'degraded'
        ? { variant: 'warning' as const, label: 'API: Degraded' }
        : isPending || isFetching
          ? { variant: 'info' as const, label: 'API: Checking' }
          : { variant: 'neutral' as const, label: 'API: Offline' };

  return (
    <PageContainer>
      <PageHeading
        eyebrow="Operations · Unconfigured Workspace"
        title="Fleet Overview"
        description="PatchOps is an AI-powered predictive patch failure analytics and controlled remediation platform for Microsoft Intune-managed Windows endpoints."
        badge={<StatusBadge variant="warning" label="Not configured" showDot />}
        actions={
          <LinkButton
            to="/integrations"
            variant="primary"
            icon={<Plug className="h-4 w-4" aria-hidden="true" />}
          >
            Configure Integrations
          </LinkButton>
        }
      />

      <div className="space-y-8">
        <div
          role="status"
          className="flex flex-col justify-between gap-4 rounded-lg border border-border border-l-[3px] border-l-warning-amber bg-surface p-4 sm:flex-row sm:items-center"
        >
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <p className="text-[14px] font-medium text-text-primary">
                Workspace not connected to Microsoft Intune
              </p>
              <StatusBadge variant="error" label="Intune not connected" showDot />
            </div>
            <p className="text-[13px] leading-[1.45] text-text-muted">
              This is an unconfigured workspace. No endpoint telemetry, prediction
              scores, or remediation records have been synchronized.
            </p>
          </div>
          <div className="shrink-0">
            <StatusBadge
              variant={backendBadge.variant}
              label={backendBadge.label}
              showDot
            />
          </div>
        </div>

        <EmptyState
          icon={Layers}
          title="No fleet telemetry available yet"
          description="Device inventory, patch compliance posture, failure risk assessments, and remediation queues will appear on Fleet Overview after Microsoft Intune integration is connected and an initial telemetry sync completes."
          detail="Intune Integration: Not connected · Environment: Not configured"
          action={
            <div className="flex flex-wrap items-center justify-center gap-3">
              <LinkButton
                to="/integrations"
                variant="primary"
                icon={<ArrowRight className="h-4 w-4" aria-hidden="true" />}
              >
                Go to Integrations
              </LinkButton>
              <LinkButton to="/settings" variant="secondary">
                View Workspace Settings
              </LinkButton>
            </div>
          }
        />

        <section className="rounded-lg border border-border bg-surface p-5">
          <SectionHeading
            eyebrow="Onboarding Sequence"
            title="Workspace readiness checklist"
            description="Telemetry and operational workflows activate sequentially as backend services and Intune permissions are configured."
            className="mb-4"
          />

          <div className="divide-y divide-border border-t border-border">
            {WORKSPACE_PREREQUISITES.map((item) => (
              <div
                key={item.step}
                className="flex flex-col justify-between gap-3 py-4 sm:flex-row sm:items-center"
              >
                <div className="flex items-start gap-3">
                  <span className="mt-0.5 rounded-sm border border-border bg-raised-surface px-2 py-0.5 font-mono text-[12px] text-text-muted">
                    {item.step}
                  </span>
                  <div className="space-y-0.5">
                    <h3 className="text-[14px] font-semibold text-text-primary">
                      {item.title}
                    </h3>
                    <p className="max-w-2xl text-[13px] leading-[1.45] text-text-muted">
                      {item.description}
                    </p>
                  </div>
                </div>
                <div className="shrink-0">
                  <StatusBadge variant={item.variant} label={item.status} showDot />
                </div>
              </div>
            ))}
          </div>

          <div className="mt-4 flex items-center gap-2 border-t border-border pt-4 text-[13px] text-text-muted">
            <ShieldCheck
              className="h-4 w-4 shrink-0 text-accent-forest"
              aria-hidden="true"
            />
            <span>
              Controlled remediation policy: all remediation executions require
              explicit authorized review and post-action verification.
            </span>
          </div>
        </section>
      </div>
    </PageContainer>
  );
}
