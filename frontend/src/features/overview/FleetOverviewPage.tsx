import { useState } from 'react';
import { ArrowRight, Plug, ShieldAlert } from 'lucide-react';
import { useDemoContext } from '@/app/DemoContext';
import { ChartCard } from '@/components/charts/ChartCard';
import { CHART_COLORS } from '@/components/charts/chartPalette';
import { DistributionBarChart } from '@/components/charts/DistributionBarChart';
import { DonutChart } from '@/components/charts/DonutChart';
import { TrendLineChart } from '@/components/charts/TrendLineChart';
import { PageContainer } from '@/components/layout/PageContainer';
import { PageHeading } from '@/components/layout/PageHeading';
import { DemoBanner } from '@/components/ui/DemoBanner';
import { KpiCard } from '@/components/ui/KpiCard';
import { LinkButton } from '@/components/ui/LinkButton';
import { SectionHeading } from '@/components/ui/SectionHeading';
import { StatusBadge } from '@/components/ui/StatusBadge';
import type { DemoDevice, TimeRangeFilter } from '@/data/demo';
import { DeviceDetailDrawer } from '@/features/devices/DeviceDetailDrawer';
import { useBackendHealth } from '@/hooks/useBackendHealth';
import {
  useDemoAnalyticsQuery,
  useDemoFleetSummary,
} from '@/hooks/useDemoData';
import { cn } from '@/lib/cn';
import { formatTimestampUtc } from '@/lib/formatters';

export interface FleetOverviewPageProps {}

const TIME_RANGES: readonly { value: TimeRangeFilter; label: string }[] = [
  { value: '7d', label: '7D' },
  { value: '30d', label: '30D' },
  { value: '90d', label: '90D' },
];

export function FleetOverviewPage(_props: FleetOverviewPageProps) {
  const { selectedTimeRange, setSelectedTimeRange, auditLogs } = useDemoContext();
  const { metrics, devices, patchRecords } = useDemoFleetSummary();
  const { data: analytics } = useDemoAnalyticsQuery(selectedTimeRange);
  const { data: health, isPending, isFetching, isError } = useBackendHealth();
  const [selectedDevice, setSelectedDevice] = useState<DemoDevice | null>(null);

  const backendBadge = isError
    ? { variant: 'neutral' as const, label: 'API: Offline' }
    : health?.status === 'ok'
      ? { variant: 'success' as const, label: 'API: Connected' }
      : health?.status === 'degraded'
        ? { variant: 'warning' as const, label: 'API: Degraded' }
        : isPending || isFetching
          ? { variant: 'info' as const, label: 'API: Checking' }
          : { variant: 'neutral' as const, label: 'API: Offline' };

  const riskDonutData = [
    { name: 'Low Risk', value: metrics.lowRiskDevices, color: CHART_COLORS.forest },
    { name: 'Medium Risk', value: metrics.mediumRiskDevices, color: CHART_COLORS.amber },
    { name: 'High Risk', value: metrics.highRiskDevices, color: CHART_COLORS.rust },
  ];

  const recentFailures = patchRecords
    .filter((rec) => rec.outcome === 'failed' || rec.outcome === 'rolled_back')
    .slice(0, 5);

  const highRiskDevices = devices
    .filter((d) => d.riskLevel === 'high')
    .sort((a, b) => b.illustrativeRiskScore - a.illustrativeRiskScore);

  const recentActivity = auditLogs.slice(0, 5);

  return (
    <PageContainer>
      <PageHeading
        eyebrow="Operations · Demonstration Workspace"
        title="Fleet Overview"
        description="Endpoint patch compliance posture, failure telemetry, illustrative risk breakdown, and approval-gated remediation queue across Windows devices."
        badge={<StatusBadge variant="info" label="Demo Dataset Active" showDot />}
        actions={
          <div className="flex flex-wrap items-center gap-2">
            <div
              role="group"
              aria-label="Analytics time range"
              className="inline-flex rounded-md border border-border bg-surface p-0.5"
            >
              {TIME_RANGES.map((item) => (
                <button
                  key={item.value}
                  type="button"
                  onClick={() => setSelectedTimeRange(item.value)}
                  className={cn(
                    'rounded px-2.5 py-1 text-[12px] font-medium transition-colors',
                    selectedTimeRange === item.value
                      ? 'bg-accent-forest text-on-accent'
                      : 'text-text-muted hover:text-text-primary',
                  )}
                >
                  {item.label}
                </button>
              ))}
            </div>
            <LinkButton
              to="/remediation"
              variant="primary"
              icon={<ShieldAlert className="h-4 w-4" aria-hidden="true" />}
            >
              Review Queue ({metrics.pendingRemediations})
            </LinkButton>
          </div>
        }
      />

      <div className="space-y-6">
        <DemoBanner
          title="Demonstration telemetry active — Microsoft Intune is not connected"
          description="Displayed fleet metrics, KB failures, and risk counts come from a deterministic local demonstration dataset of 24 Windows endpoints. No live Intune commands are executed."
          badgeLabel="DEMO DATA"
          variant="info"
          action={
            <div className="flex items-center gap-2">
              <StatusBadge
                variant={backendBadge.variant}
                label={backendBadge.label}
                showDot
              />
              <LinkButton
                to="/integrations"
                variant="secondary"
                size="sm"
                icon={<Plug className="h-3.5 w-3.5" aria-hidden="true" />}
              >
                Integrations
              </LinkButton>
            </div>
          }
        />

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
          <KpiCard
            label="Managed Devices"
            value={metrics.totalDevices}
            trendText="Demo fleet"
            trendDirection="neutral"
          />
          <KpiCard
            label="Compliant Devices"
            value={metrics.compliantDevices}
            trendText={`${metrics.complianceRatePct}% compliant`}
            trendDirection="positive"
            valueClassName="text-accent-forest"
          />
          <KpiCard
            label="Non-Compliant"
            value={metrics.nonCompliantDevices}
            trendText={`${metrics.pendingComplianceDevices} pending`}
            trendDirection="negative"
            valueClassName="text-error-rust"
          />
          <KpiCard
            label="Failed Patches"
            value={metrics.failedPatchInstallations}
            trendText="Across 7 endpoints"
            trendDirection="negative"
          />
          <KpiCard
            label="High-Risk Devices"
            value={metrics.highRiskDevices}
            trendText="Illustrative score >= 75"
            trendDirection="negative"
            valueClassName="text-error-rust"
          />
          <KpiCard
            label="Pending Remediations"
            value={metrics.pendingRemediations}
            trendText={`${metrics.approvedRemediations} approved`}
            trendDirection={metrics.pendingRemediations > 0 ? 'neutral' : 'positive'}
            valueClassName="text-warning-amber"
          />
        </div>

        <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
          <ChartCard
            title="Patch Compliance Trend"
            subtitle={`Share of compliant vs. non-compliant endpoints (${selectedTimeRange.toUpperCase()} demo window)`}
            badge={<StatusBadge variant="neutral" label="Demo trend" />}
            className="xl:col-span-2"
            heightClassName="h-[270px]"
            isEmpty={!analytics || analytics.complianceTrend.length === 0}
          >
            <TrendLineChart
              data={(analytics?.complianceTrend ?? []).map((pt) => ({ ...pt }))}
              xKey="dateLabel"
              variant="area"
              yAxisUnit="%"
              yDomain={[0, 100]}
              series={[
                { dataKey: 'compliantPct', label: 'Compliant %', color: CHART_COLORS.forest },
                { dataKey: 'nonCompliantPct', label: 'Non-Compliant %', color: CHART_COLORS.rust },
                { dataKey: 'pendingPct', label: 'Pending %', color: CHART_COLORS.blue },
              ]}
            />
          </ChartCard>

          <ChartCard
            title="Device Risk Distribution"
            subtitle="Illustrative failure risk tiers across 24 demo devices"
            badge={<StatusBadge variant="info" label="Illustrative" />}
            heightClassName="h-[270px]"
          >
            <DonutChart
              data={riskDonutData}
              centerValue={metrics.totalDevices}
              centerLabel="Endpoints"
              valueSuffix=" devices"
            />
          </ChartCard>
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <ChartCard
            title="Patch Installations vs. Failures"
            subtitle={`Successful installs vs. failed attempts (${selectedTimeRange.toUpperCase()} demo snapshots)`}
            heightClassName="h-[250px]"
            isEmpty={!analytics || analytics.complianceTrend.length === 0}
          >
            <DistributionBarChart
              data={(analytics?.complianceTrend ?? []).map((pt) => ({ ...pt }))}
              xKey="dateLabel"
              series={[
                { dataKey: 'installedCount', label: 'Installed', color: CHART_COLORS.forest, stackId: 'outcomes' },
                { dataKey: 'failedCount', label: 'Failed', color: CHART_COLORS.rust, stackId: 'outcomes' },
              ]}
            />
          </ChartCard>

          <ChartCard
            title="Operating System Distribution"
            subtitle="Compliance split across Windows 11, Windows 10, and Windows Server 2022"
            heightClassName="h-[250px]"
            isEmpty={!analytics || analytics.osDistribution.length === 0}
          >
            <DistributionBarChart
              data={(analytics?.osDistribution ?? []).map((row) => ({ ...row }))}
              xKey="label"
              layout="vertical"
              series={[
                { dataKey: 'compliant', label: 'Compliant', color: CHART_COLORS.forest, stackId: 'os' },
                { dataKey: 'pending', label: 'Pending', color: CHART_COLORS.blue, stackId: 'os' },
                { dataKey: 'nonCompliant', label: 'Non-Compliant', color: CHART_COLORS.rust, stackId: 'os' },
              ]}
            />
          </ChartCard>
        </div>

        <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
          <section className="overflow-hidden rounded-lg border border-border bg-surface xl:col-span-2">
            <div className="flex items-center justify-between border-b border-border px-5 py-4">
              <SectionHeading
                title="Recent Patch Failures"
                description="Click any endpoint to inspect patch telemetry and error diagnostics."
              />
              <LinkButton to="/devices" variant="ghost" size="sm">
                All devices
                <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
              </LinkButton>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-[13px]">
                <thead className="border-b border-border bg-raised-surface text-[11px] font-semibold uppercase text-text-muted">
                  <tr>
                    <th className="px-4 py-2.5">Device</th>
                    <th className="px-4 py-2.5">KB Article</th>
                    <th className="px-4 py-2.5">Error Code</th>
                    <th className="px-4 py-2.5">Failure Reason</th>
                    <th className="px-4 py-2.5">Timestamp</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {recentFailures.map((rec) => {
                    const matchedDevice = devices.find(
                      (d) => d.deviceId === rec.deviceId,
                    );
                    return (
                      <tr
                        key={rec.id}
                        onClick={() => {
                          if (matchedDevice) setSelectedDevice(matchedDevice);
                        }}
                        className="cursor-pointer transition-colors hover:bg-text-primary/3"
                      >
                        <td className="whitespace-nowrap px-4 py-3 font-mono font-medium text-accent-forest">
                          {rec.deviceName}
                        </td>
                        <td className="whitespace-nowrap px-4 py-3 font-mono text-text-primary">
                          {rec.kbNumber}
                        </td>
                        <td className="px-4 py-3 font-mono text-error-rust">
                          {rec.errorCode ?? 'N/A'}
                        </td>
                        <td className="max-w-xs truncate px-4 py-3 text-text-muted">
                          {rec.failureReason}
                        </td>
                        <td className="whitespace-nowrap px-4 py-3 font-mono text-[12px] text-text-muted">
                          {formatTimestampUtc(rec.timestamp)}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </section>

          <div className="space-y-6">
            <section className="rounded-lg border border-border bg-surface p-5">
              <div className="mb-3 flex items-center justify-between">
                <h3 className="text-[15px] font-semibold text-text-primary">
                  High-Risk Endpoints (Illustrative)
                </h3>
                <LinkButton to="/predictions" variant="ghost" size="sm">
                  Details
                </LinkButton>
              </div>
              <div className="divide-y divide-border">
                {highRiskDevices.map((dev) => (
                  <button
                    key={dev.id}
                    type="button"
                    onClick={() => setSelectedDevice(dev)}
                    className="flex w-full items-center justify-between gap-3 py-2.5 text-left transition-colors hover:bg-text-primary/3"
                  >
                    <div className="min-w-0">
                      <p className="font-mono text-[13px] font-medium text-text-primary">
                        {dev.deviceName}
                      </p>
                      <p className="truncate text-[12px] text-text-muted">
                        {dev.operatingSystem} {dev.osVersion} · {dev.freeDiskGb.toFixed(1)} GB free
                      </p>
                    </div>
                    <StatusBadge
                      variant="error"
                      label={`${dev.illustrativeRiskScore}%`}
                      showDot
                    />
                  </button>
                ))}
              </div>
            </section>

            <section className="rounded-lg border border-border bg-surface p-5">
              <div className="mb-3 flex items-center justify-between">
                <h3 className="text-[15px] font-semibold text-text-primary">
                  Recent Activity Feed (Demo)
                </h3>
                <LinkButton to="/audit" variant="ghost" size="sm">
                  Audit log
                </LinkButton>
              </div>
              <div className="divide-y divide-border">
                {recentActivity.map((item) => (
                  <div key={item.id} className="space-y-1 py-2.5">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-[12px] font-medium text-text-primary">
                        {item.action}
                      </span>
                      <StatusBadge variant="neutral" label={item.outcome} />
                    </div>
                    <p className="font-mono text-[11px] text-text-muted">
                      {item.targetResource} · {formatTimestampUtc(item.timestamp)}
                    </p>
                  </div>
                ))}
              </div>
            </section>
          </div>
        </div>
      </div>

      <DeviceDetailDrawer
        device={selectedDevice}
        onClose={() => setSelectedDevice(null)}
      />
    </PageContainer>
  );
}
