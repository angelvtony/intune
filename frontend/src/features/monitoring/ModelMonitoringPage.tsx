import { ChartCard } from '@/components/charts/ChartCard';
import { CHART_COLORS } from '@/components/charts/chartPalette';
import { DistributionBarChart } from '@/components/charts/DistributionBarChart';
import { TrendLineChart } from '@/components/charts/TrendLineChart';
import { PageContainer } from '@/components/layout/PageContainer';
import { PageHeading } from '@/components/layout/PageHeading';
import { DemoBanner } from '@/components/ui/DemoBanner';
import { KpiCard } from '@/components/ui/KpiCard';
import { SectionHeading } from '@/components/ui/SectionHeading';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { useDemoModelMonitoringQuery } from '@/hooks/useDemoData';
import { formatTimestampUtc } from '@/lib/formatters';

export interface ModelMonitoringPageProps {}

export function ModelMonitoringPage(_props: ModelMonitoringPageProps) {
  const { data: monitoring } = useDemoModelMonitoringQuery();

  if (!monitoring) {
    return null;
  }

  return (
    <PageContainer>
      <PageHeading
        eyebrow="Intelligence · Illustrative Model Telemetry"
        title="Model Monitoring"
        description="Illustrative evaluation metrics, prediction bucket distributions, and synthetic Population Stability Index (PSI) drift tracking."
        badge={
          <StatusBadge
            variant="warning"
            label="Illustrative Demo Metrics"
            showDot
          />
        }
      />

      <div className="space-y-6">
        <DemoBanner
          variant="warning"
          badgeLabel="NO LIVE PRODUCTION DRIFT"
          title="All metrics below are illustrative demo indicators — no production model is deployed"
          description="Precision, recall, F1, and PSI drift figures visualize planned monitoring workflows against synthetic 6-week sample checkpoints. No real production drift has been detected."
        />

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <KpiCard
            label="Illustrative Precision (Demo)"
            value={`${Math.round(monitoring.illustrativePrecision * 100)}%`}
            trendText="Synthetic benchmark"
            trendDirection="neutral"
            sublabel={monitoring.referenceModelVersion}
          />
          <KpiCard
            label="Illustrative Recall (Demo)"
            value={`${Math.round(monitoring.illustrativeRecall * 100)}%`}
            trendText="Synthetic benchmark"
            trendDirection="neutral"
            sublabel={monitoring.referenceModelVersion}
          />
          <KpiCard
            label="Illustrative F1 Score (Demo)"
            value={`${Math.round(monitoring.illustrativeF1 * 100)}%`}
            trendText="Synthetic benchmark"
            trendDirection="neutral"
            sublabel={monitoring.referenceModelVersion}
          />
          <KpiCard
            label="Sample Endpoints (Demo)"
            value={monitoring.evaluationSampleSize}
            trendText={`Evaluated ${formatTimestampUtc(monitoring.lastEvaluatedAt).slice(0, 10)}`}
            trendDirection="neutral"
          />
        </div>

        <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
          <ChartCard
            title="Drift Monitoring Visualization (Illustrative PSI)"
            subtitle="Synthetic Population Stability Index vs. 0.20 alert threshold (Demo only)"
            badge={<StatusBadge variant="warning" label="Illustrative Demo" />}
            heightClassName="h-[260px]"
          >
            <TrendLineChart
              data={monitoring.trendSeries.map((pt) => ({ ...pt }))}
              xKey="period"
              yDomain={[0, 0.3]}
              referenceLine={{
                y: 0.2,
                label: 'PSI Threshold (0.20)',
                color: CHART_COLORS.amber,
              }}
              series={[
                {
                  dataKey: 'illustrativePsi',
                  label: 'Illustrative PSI (Demo)',
                  color: CHART_COLORS.blue,
                },
              ]}
            />
          </ChartCard>

          <ChartCard
            title="Prediction Distribution by Risk Bucket (Demo)"
            subtitle="Synthetic score calibration counts split by illustrative risk classification"
            badge={<StatusBadge variant="warning" label="Illustrative Demo" />}
            heightClassName="h-[260px]"
          >
            <DistributionBarChart
              data={monitoring.predictionDistribution.map((b) => ({ ...b }))}
              xKey="bucket"
              series={[
                {
                  dataKey: 'lowRiskCount',
                  label: 'Low Risk',
                  color: CHART_COLORS.forest,
                  stackId: 'bucket',
                },
                {
                  dataKey: 'mediumRiskCount',
                  label: 'Medium Risk',
                  color: CHART_COLORS.amber,
                  stackId: 'bucket',
                },
                {
                  dataKey: 'highRiskCount',
                  label: 'High Risk',
                  color: CHART_COLORS.rust,
                  stackId: 'bucket',
                },
              ]}
            />
          </ChartCard>
        </div>

        <ChartCard
          title="Illustrative Precision, Recall & F1 History (Demo)"
          subtitle="Weekly synthetic classification metrics — not measured from live production outcomes"
          badge={<StatusBadge variant="warning" label="Illustrative Demo" />}
          heightClassName="h-[250px]"
        >
          <TrendLineChart
            data={monitoring.trendSeries.map((pt) => ({ ...pt }))}
            xKey="period"
            yDomain={[0.6, 1.0]}
            series={[
              {
                dataKey: 'illustrativePrecision',
                label: 'Illustrative Precision',
                color: CHART_COLORS.forest,
              },
              {
                dataKey: 'illustrativeRecall',
                label: 'Illustrative Recall',
                color: CHART_COLORS.blue,
              },
              {
                dataKey: 'illustrativeF1',
                label: 'Illustrative F1',
                color: CHART_COLORS.amber,
              },
            ]}
          />
        </ChartCard>

        <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
          <section className="overflow-hidden rounded-lg border border-border bg-surface">
            <div className="border-b border-border px-5 py-4">
              <SectionHeading
                title="Model Health Indicators (Demo)"
                description="Diagnostic placeholders illustrating future production health checks."
              />
            </div>
            <div className="divide-y divide-border">
              {monitoring.healthIndicators.map((ind) => (
                <div
                  key={ind.id}
                  className="flex flex-col justify-between gap-2 px-5 py-3.5 sm:flex-row sm:items-center"
                >
                  <div className="space-y-0.5">
                    <p className="text-[14px] font-medium text-text-primary">
                      {ind.metric}
                    </p>
                    <p className="text-[12px] text-text-muted">{ind.note}</p>
                  </div>
                  <div className="flex shrink-0 items-center gap-2.5">
                    <span className="font-mono text-[13px] font-semibold text-text-primary">
                      {ind.valueLabel}
                    </span>
                    <StatusBadge
                      variant={ind.status}
                      label={ind.statusText}
                      showDot
                    />
                  </div>
                </div>
              ))}
            </div>
          </section>

          <section className="overflow-hidden rounded-lg border border-border bg-surface">
            <div className="border-b border-border px-5 py-4">
              <SectionHeading
                title="Evaluation History (Illustrative Checkpoints)"
                description="Weekly synthetic validation series across demo time periods."
              />
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-[13px]">
                <thead className="border-b border-border bg-raised-surface text-[11px] font-semibold uppercase text-text-muted">
                  <tr>
                    <th className="px-4 py-2.5">Checkpoint</th>
                    <th className="px-4 py-2.5">Precision (Demo)</th>
                    <th className="px-4 py-2.5">Recall (Demo)</th>
                    <th className="px-4 py-2.5">F1 (Demo)</th>
                    <th className="px-4 py-2.5">PSI (Demo)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {monitoring.trendSeries.map((pt) => (
                    <tr key={pt.period}>
                      <td className="px-4 py-2.5 font-mono text-text-primary">
                        {pt.period}
                      </td>
                      <td className="px-4 py-2.5 font-mono text-text-primary">
                        {pt.illustrativePrecision.toFixed(2)}
                      </td>
                      <td className="px-4 py-2.5 font-mono text-text-primary">
                        {pt.illustrativeRecall.toFixed(2)}
                      </td>
                      <td className="px-4 py-2.5 font-mono text-text-primary">
                        {pt.illustrativeF1.toFixed(2)}
                      </td>
                      <td className="px-4 py-2.5 font-mono text-accent-forest">
                        {pt.illustrativePsi.toFixed(2)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </div>
      </div>
    </PageContainer>
  );
}
