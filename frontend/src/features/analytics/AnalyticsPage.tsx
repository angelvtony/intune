import { useMemo, useState } from 'react';
import { useDemoContext } from '@/app/DemoContext';
import { ChartCard } from '@/components/charts/ChartCard';
import {
  CHART_COLORS,
  CHART_SERIES_PALETTE,
} from '@/components/charts/chartPalette';
import { DistributionBarChart } from '@/components/charts/DistributionBarChart';
import { DonutChart } from '@/components/charts/DonutChart';
import { TrendLineChart } from '@/components/charts/TrendLineChart';
import { PageContainer } from '@/components/layout/PageContainer';
import { PageHeading } from '@/components/layout/PageHeading';
import { DemoBanner } from '@/components/ui/DemoBanner';
import { KpiCard } from '@/components/ui/KpiCard';
import { StatusBadge } from '@/components/ui/StatusBadge';
import {
  getFailureCategoryBreakdown,
  getOsDistribution,
  type TimeRangeFilter,
} from '@/data/demo';
import { useDemoAnalyticsQuery, useDemoFleetSummary } from '@/hooks/useDemoData';
import { cn } from '@/lib/cn';

export interface AnalyticsPageProps {}

const TIME_RANGES: readonly { value: TimeRangeFilter; label: string }[] = [
  { value: '7d', label: 'Last 7 Days' },
  { value: '30d', label: 'Last 30 Days' },
  { value: '90d', label: 'Last 90 Days' },
];

export function AnalyticsPage(_props: AnalyticsPageProps) {
  const { selectedTimeRange, setSelectedTimeRange } = useDemoContext();
  const { devices, predictions } = useDemoFleetSummary();
  const { data: analytics } = useDemoAnalyticsQuery(selectedTimeRange);
  const [osFilter, setOsFilter] = useState<string>('all');

  const osOptions = useMemo(
    () => Array.from(new Set(devices.map((d) => d.operatingSystem))).sort(),
    [devices],
  );

  const scopedDevices = useMemo(
    () =>
      osFilter === 'all'
        ? devices
        : devices.filter((d) => d.operatingSystem === osFilter),
    [devices, osFilter],
  );

  const scopedPredictions = useMemo(
    () =>
      osFilter === 'all'
        ? predictions
        : predictions.filter((p) => p.operatingSystem === osFilter),
    [predictions, osFilter],
  );

  const scopedOsDistribution = useMemo(
    () => getOsDistribution(scopedDevices),
    [scopedDevices],
  );

  const scopedFailureCategories = useMemo(() => {
    const breakdown = getFailureCategoryBreakdown(scopedPredictions);
    return breakdown.map((item, idx) => ({
      name: item.name,
      value: item.value,
      color: CHART_SERIES_PALETTE[idx % CHART_SERIES_PALETTE.length] ?? CHART_COLORS.blue,
    }));
  }, [scopedPredictions]);

  const scopedRiskDonut = useMemo(() => {
    const low = scopedDevices.filter((d) => d.riskLevel === 'low').length;
    const med = scopedDevices.filter((d) => d.riskLevel === 'medium').length;
    const high = scopedDevices.filter((d) => d.riskLevel === 'high').length;
    return [
      { name: 'Low Risk', value: low, color: CHART_COLORS.forest },
      { name: 'Medium Risk', value: med, color: CHART_COLORS.amber },
      { name: 'High Risk', value: high, color: CHART_COLORS.rust },
    ];
  }, [scopedDevices]);

  const compliancePct =
    scopedDevices.length > 0
      ? (
          (scopedDevices.filter((d) => d.patchCompliance === 'compliant').length /
            scopedDevices.length) *
          100
        ).toFixed(1)
      : '0.0';

  const totalFailedUpdates = scopedDevices.reduce(
    (sum, dev) => sum + dev.failedUpdatesCount,
    0,
  );

  return (
    <PageContainer>
      <PageHeading
        eyebrow="Intelligence · Fleet Patch Reporting"
        title="Analytics"
        description="Compliance trends, monthly patch failure patterns, OS-level posture, KB outcomes, failure categories, and endpoint health trends."
        badge={<StatusBadge variant="info" label="Demo Analytics" showDot />}
        actions={
          <div className="flex flex-wrap items-center gap-2.5">
            <select
              value={osFilter}
              onChange={(e) => setOsFilter(e.target.value)}
              aria-label="Filter analytics by operating system"
              className="h-9 rounded-md border border-border bg-surface px-3 text-[13px] text-text-primary focus:border-accent-forest"
            >
              <option value="all">All OS editions ({devices.length})</option>
              {osOptions.map((os) => (
                <option key={os} value={os}>
                  {os}
                </option>
              ))}
            </select>

            <div
              role="group"
              aria-label="Date range filter"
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
          </div>
        }
      />

      <div className="space-y-6">
        <DemoBanner
          title="Analytical reports derived from the consistent PatchOps demo fleet dataset"
          description="Use the OS selector and date-range controls above to slice endpoint distribution, failure categories, and historical trends."
          badgeLabel="DEMO ANALYTICS"
        />

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <KpiCard
            label="Scoped Endpoints"
            value={scopedDevices.length}
            trendText={osFilter === 'all' ? 'Full demo fleet' : osFilter}
            trendDirection="neutral"
          />
          <KpiCard
            label="Scoped Compliance Rate"
            value={`${compliancePct}%`}
            trendText="Current snapshot"
            trendDirection="positive"
            valueClassName="text-accent-forest"
          />
          <KpiCard
            label="Failed Update Events"
            value={totalFailedUpdates}
            trendText="Active failed KB records"
            trendDirection={totalFailedUpdates > 0 ? 'negative' : 'positive'}
            valueClassName={totalFailedUpdates > 0 ? 'text-error-rust' : 'text-accent-forest'}
          />
          <KpiCard
            label="Time Window"
            value={selectedTimeRange.toUpperCase()}
            trendText="Interactive reporting period"
            trendDirection="neutral"
          />
        </div>

        <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
          <ChartCard
            title="Patch Compliance Over Time"
            subtitle={`Compliant, pending, and non-compliant fleet percentage (${selectedTimeRange.toUpperCase()})`}
            heightClassName="h-[260px]"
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
            title="Monthly Patch Failure Trends"
            subtitle="Monthly installs, failures, and servicing rollbacks (Jul–Dec Demo)"
            heightClassName="h-[260px]"
            isEmpty={!analytics || analytics.monthlyFailures.length === 0}
          >
            <DistributionBarChart
              data={(analytics?.monthlyFailures ?? []).map((pt) => ({ ...pt }))}
              xKey="month"
              series={[
                { dataKey: 'installed', label: 'Installed', color: CHART_COLORS.forest },
                { dataKey: 'failures', label: 'Failures', color: CHART_COLORS.rust },
                { dataKey: 'rollbackCount', label: 'Rollbacks', color: CHART_COLORS.amber },
              ]}
            />
          </ChartCard>
        </div>

        <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
          <ChartCard
            title="OS-Wise Compliance"
            subtitle={
              osFilter === 'all'
                ? 'Endpoint compliance grouped by Windows release'
                : `Filtered to ${osFilter}`
            }
            heightClassName="h-[260px]"
            isEmpty={scopedOsDistribution.length === 0}
          >
            <DistributionBarChart
              data={scopedOsDistribution.map((row) => ({ ...row }))}
              xKey="label"
              layout="vertical"
              series={[
                { dataKey: 'compliant', label: 'Compliant', color: CHART_COLORS.forest, stackId: 'os' },
                { dataKey: 'pending', label: 'Pending', color: CHART_COLORS.blue, stackId: 'os' },
                { dataKey: 'nonCompliant', label: 'Non-Compliant', color: CHART_COLORS.rust, stackId: 'os' },
              ]}
            />
          </ChartCard>

          <ChartCard
            title="Update-Wise Installation Success"
            subtitle="KB outcome distribution across the 24-endpoint demo dataset"
            heightClassName="h-[260px]"
            isEmpty={!analytics || analytics.updateOutcomes.length === 0}
          >
            <DistributionBarChart
              data={(analytics?.updateOutcomes ?? []).map((row) => ({ ...row }))}
              xKey="kbNumber"
              series={[
                { dataKey: 'installed', label: 'Installed', color: CHART_COLORS.forest, stackId: 'kb' },
                { dataKey: 'pending', label: 'Pending', color: CHART_COLORS.blue, stackId: 'kb' },
                { dataKey: 'failed', label: 'Failed', color: CHART_COLORS.rust, stackId: 'kb' },
              ]}
            />
          </ChartCard>
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          <ChartCard
            title="Failure Category Breakdown"
            subtitle="Root-cause split for medium & high-risk scoped endpoints"
            heightClassName="h-[260px]"
            isEmpty={scopedFailureCategories.length === 0}
            emptyMessage="No medium or high-risk failure categories for the selected OS filter."
          >
            <DonutChart
              data={scopedFailureCategories}
              centerValue={scopedFailureCategories.reduce((sum, x) => sum + x.value, 0)}
              centerLabel="At-Risk"
              valueSuffix=" endpoints"
            />
          </ChartCard>

          <ChartCard
            title="Risk Distribution"
            subtitle={
              osFilter === 'all'
                ? 'Fleet risk breakdown (Illustrative Demo)'
                : `Risk breakdown for ${osFilter}`
            }
            heightClassName="h-[260px]"
            isEmpty={scopedDevices.length === 0}
          >
            <DonutChart
              data={scopedRiskDonut}
              centerValue={scopedDevices.length}
              centerLabel="Endpoints"
              valueSuffix=" devices"
            />
          </ChartCard>

          <ChartCard
            title="Device Health Trends"
            subtitle={`Healthy, degraded, and critical endpoint counts (${selectedTimeRange.toUpperCase()})`}
            heightClassName="h-[260px]"
            isEmpty={!analytics || analytics.healthTrend.length === 0}
          >
            <TrendLineChart
              data={(analytics?.healthTrend ?? []).map((pt) => ({ ...pt }))}
              xKey="dateLabel"
              series={[
                { dataKey: 'healthyCount', label: 'Healthy', color: CHART_COLORS.forest },
                { dataKey: 'degradedCount', label: 'Degraded', color: CHART_COLORS.amber },
                { dataKey: 'criticalCount', label: 'Critical', color: CHART_COLORS.rust },
              ]}
            />
          </ChartCard>
        </div>
      </div>
    </PageContainer>
  );
}
