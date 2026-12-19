import { Plug, ShieldCheck } from 'lucide-react';
import { PageContainer } from '@/components/layout/PageContainer';
import { PageHeading } from '@/components/layout/PageHeading';
import { DemoBanner } from '@/components/ui/DemoBanner';
import { LinkButton } from '@/components/ui/LinkButton';
import { SectionHeading } from '@/components/ui/SectionHeading';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { useBackendHealth } from '@/hooks/useBackendHealth';
import { useDemoIntegrationQuery } from '@/hooks/useDemoData';

export interface IntegrationsPageProps {}

export function IntegrationsPage(_props: IntegrationsPageProps) {
  const { data: integration } = useDemoIntegrationQuery();
  const { data: health, isPending, isFetching, isError } = useBackendHealth();

  const backendStatus = isError
    ? { variant: 'neutral' as const, label: 'Backend API: Offline' }
    : health?.status === 'ok'
      ? { variant: 'success' as const, label: 'Backend API: Connected' }
      : health?.status === 'degraded'
        ? { variant: 'warning' as const, label: 'Backend API: Degraded' }
        : isPending || isFetching
          ? { variant: 'info' as const, label: 'Backend API: Checking' }
          : { variant: 'neutral' as const, label: 'Backend API: Offline' };

  if (!integration) {
    return null;
  }

  return (
    <PageContainer>
      <PageHeading
        eyebrow="Configuration · External Connectors"
        title="Integrations"
        description="Microsoft Intune & Microsoft Graph connector readiness, required Entra ID permissions, and backend integration instructions."
        badge={<StatusBadge variant="warning" label="NOT CONFIGURED · DEMO MODE" showDot />}
        actions={
          <StatusBadge
            variant={backendStatus.variant}
            label={backendStatus.label}
            showDot
          />
        }
      />

      <div className="space-y-6">
        <DemoBanner
          variant="warning"
          badgeLabel="NOT CONFIGURED"
          title="Microsoft Intune integration is not configured — Demo Mode active"
          description="PatchOps is currently displaying local demonstration endpoint data. No live Microsoft Entra credentials, tenant tokens, or Microsoft Graph connections are established in the browser."
        />

        <section className="rounded-lg border border-border bg-surface p-6">
          <div className="flex flex-col justify-between gap-4 border-b border-border pb-5 sm:flex-row sm:items-start">
            <div className="flex items-start gap-3.5">
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-md border border-border bg-raised-surface text-info-blue">
                <Plug className="h-5 w-5" aria-hidden="true" />
              </div>
              <div className="space-y-1">
                <div className="flex flex-wrap items-center gap-2">
                  <h2 className="text-[16px] font-semibold text-text-primary">
                    {integration.provider}
                  </h2>
                  <StatusBadge variant="error" label="NOT CONFIGURED" showDot />
                  <StatusBadge variant="info" label="DEMO MODE" />
                </div>
                <p className="text-[13px] text-text-muted">
                  App-only OAuth2 / MSAL authentication and Graph API polling run exclusively on the FastAPI backend.
                </p>
              </div>
            </div>

            <LinkButton to="/settings" variant="secondary" size="sm">
              Data Source Preferences
            </LinkButton>
          </div>

          <dl className="mt-5 grid grid-cols-1 gap-4 text-[13px] md:grid-cols-3">
            <div className="rounded-md border border-border bg-raised-surface p-4">
              <dt className="text-[11px] font-semibold uppercase tracking-[0.4px] text-text-muted">
                Tenant Information
              </dt>
              <dd className="mt-1.5 font-mono text-text-primary">
                {integration.tenantDisplay}
              </dd>
            </div>

            <div className="rounded-md border border-border bg-raised-surface p-4">
              <dt className="text-[11px] font-semibold uppercase tracking-[0.4px] text-text-muted">
                Last Synchronization
              </dt>
              <dd className="mt-1.5 font-mono text-text-primary">
                {integration.lastSyncDisplay}
              </dd>
            </div>

            <div className="rounded-md border border-border bg-raised-surface p-4">
              <dt className="text-[11px] font-semibold uppercase tracking-[0.4px] text-text-muted">
                Active UI Data Source
              </dt>
              <dd className="mt-1.5 text-text-primary">
                {integration.syncSourceLabel}
              </dd>
            </div>
          </dl>
        </section>

        <section className="overflow-hidden rounded-lg border border-border bg-surface">
          <div className="border-b border-border px-5 py-4">
            <SectionHeading
              title="Required Microsoft Graph Permissions"
              description="Least-privilege application scopes required when backend Entra ID integration is enabled."
            />
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-[13px]">
              <thead className="border-b border-border bg-raised-surface text-[11px] font-semibold uppercase text-text-muted">
                <tr>
                  <th className="px-4 py-2.5">Permission Scope</th>
                  <th className="px-4 py-2.5">Grant Type</th>
                  <th className="px-4 py-2.5">Purpose</th>
                  <th className="px-4 py-2.5">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {integration.permissions.map((perm) => (
                  <tr key={perm.scope}>
                    <td className="px-4 py-3 font-mono text-text-primary">
                      {perm.scope}
                    </td>
                    <td className="px-4 py-3 text-text-muted">{perm.type}</td>
                    <td className="px-4 py-3 text-text-muted">{perm.purpose}</td>
                    <td className="px-4 py-3">
                      <StatusBadge variant="neutral" label={perm.consentStatus} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="rounded-lg border border-border bg-surface p-5">
          <SectionHeading
            eyebrow="Deployment Checklist"
            title="Integration setup instructions"
            description="Follow these steps on the backend host to connect a live Microsoft Intune tenant."
            className="mb-4"
          />

          <ol className="space-y-3">
            {integration.setupSteps.map((step, idx) => (
              <li
                key={step}
                className="flex items-start gap-3 rounded-md border border-border bg-raised-surface/40 px-4 py-3 text-[13px]"
              >
                <span className="mt-0.5 rounded bg-raised-surface px-2 py-0.5 font-mono text-[12px] text-accent-forest">
                  0{idx + 1}
                </span>
                <span className="leading-[1.5] text-text-primary">{step}</span>
              </li>
            ))}
          </ol>

          <div className="mt-4 flex items-center gap-2 border-t border-border pt-4 text-[12px] text-text-muted">
            <ShieldCheck
              className="h-4 w-4 shrink-0 text-accent-forest"
              aria-hidden="true"
            />
            <span>
              Credential isolation: tenant IDs, client secrets, and MSAL tokens are never stored in browser state or frontend builds.
            </span>
          </div>
        </section>
      </div>
    </PageContainer>
  );
}
