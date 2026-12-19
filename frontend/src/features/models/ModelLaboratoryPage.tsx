import { useState } from 'react';
import { FlaskConical } from 'lucide-react';
import { ChartCard } from '@/components/charts/ChartCard';
import { CHART_COLORS } from '@/components/charts/chartPalette';
import { DistributionBarChart } from '@/components/charts/DistributionBarChart';
import { PageContainer } from '@/components/layout/PageContainer';
import { PageHeading } from '@/components/layout/PageHeading';
import { DemoBanner } from '@/components/ui/DemoBanner';
import { SectionHeading } from '@/components/ui/SectionHeading';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { useDemoModelsQuery } from '@/hooks/useDemoData';
import { cn } from '@/lib/cn';
import { formatTimestampUtc } from '@/lib/formatters';

export interface ModelLaboratoryPageProps {}

export function ModelLaboratoryPage(_props: ModelLaboratoryPageProps) {
  const { data: models = [] } = useDemoModelsQuery();
  const [selectedModelId, setSelectedModelId] = useState<string>(
    models[0]?.id ?? 'model-xgb-demo',
  );

  const selectedModel =
    models.find((m) => m.id === selectedModelId) ?? models[0];

  return (
    <PageContainer>
      <PageHeading
        eyebrow="Intelligence · Demonstration Model Registry"
        title="Model Laboratory"
        description="Demonstration ML architecture records, feature specifications, and synthetic version benchmark comparisons."
        badge={
          <StatusBadge
            variant="warning"
            label="Demonstration Models Only"
            showDot
          />
        }
      />

      <div className="space-y-6">
        <DemoBanner
          variant="warning"
          badgeLabel="DEMO REGISTRY"
          title="Demonstration model records — not deployed or trained on production telemetry"
          description="Model names, feature importances, and benchmark AUC/F1 history below represent planned model structures for academic and UI review, not live trained artifacts."
        />

        <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
          {models.map((model) => {
            const isSelected = selectedModel?.id === model.id;
            return (
              <button
                key={model.id}
                type="button"
                onClick={() => setSelectedModelId(model.id)}
                className={cn(
                  'flex flex-col justify-between rounded-lg border p-5 text-left transition-colors',
                  isSelected
                    ? 'border-accent-forest bg-raised-surface'
                    : 'border-border bg-surface hover:bg-raised-surface/60',
                )}
              >
                <div className="space-y-2">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <FlaskConical
                        className="h-4 w-4 text-accent-forest"
                        aria-hidden="true"
                      />
                      <span className="font-mono text-[14px] font-semibold text-text-primary">
                        {model.name}
                      </span>
                    </div>
                    <StatusBadge
                      variant={
                        model.status === 'Candidate (Demo)'
                          ? 'info'
                          : model.status === 'Benchmark (Demo)'
                            ? 'warning'
                            : 'neutral'
                      }
                      label={model.status}
                      showDot
                    />
                  </div>
                  <p className="font-mono text-[12px] text-accent-forest">
                    {model.version}
                  </p>
                  <p className="text-[13px] text-text-muted">
                    {model.modelType}
                  </p>
                </div>

                <div className="mt-4 flex items-center justify-between border-t border-border pt-3 text-[12px] text-text-muted">
                  <span>Last evaluated</span>
                  <span className="font-mono text-text-primary">
                    {formatTimestampUtc(model.lastEvaluationDate)}
                  </span>
                </div>
              </button>
            );
          })}
        </div>

        {selectedModel ? (
          <div className="space-y-6">
            <section className="rounded-lg border border-border bg-surface p-5">
              <SectionHeading
                eyebrow="Selected Demonstration Record"
                title={`${selectedModel.name} (${selectedModel.version})`}
                description={selectedModel.trainingDatasetDescription}
                action={
                  <StatusBadge variant="warning" label={selectedModel.status} showDot />
                }
              />

              <div className="mt-5 grid grid-cols-1 gap-6 xl:grid-cols-2">
                <ChartCard
                  title="Illustrative Feature Importance"
                  subtitle="Relative contribution weights defined in demonstration model specification"
                  badge={<StatusBadge variant="warning" label="Illustrative" />}
                  heightClassName="h-[250px]"
                  className="bg-raised-surface/40"
                >
                  <DistributionBarChart
                    data={selectedModel.features.map((f) => ({
                      feature: f.name,
                      importance: Number((f.illustrativeImportance * 100).toFixed(1)),
                    }))}
                    xKey="feature"
                    layout="vertical"
                    yAxisUnit="%"
                    showLegend={false}
                    series={[
                      {
                        dataKey: 'importance',
                        label: 'Illustrative Weight',
                        color: CHART_COLORS.forest,
                      },
                    ]}
                  />
                </ChartCard>

                <div className="overflow-hidden rounded-lg border border-border">
                  <div className="border-b border-border bg-raised-surface px-4 py-3">
                    <h4 className="text-[14px] font-semibold text-text-primary">
                      Feature Schema ({selectedModel.features.length} inputs)
                    </h4>
                  </div>
                  <div className="overflow-x-auto">
                    <table className="w-full text-left text-[13px]">
                      <thead className="border-b border-border bg-raised-surface/60 text-[11px] font-semibold uppercase text-text-muted">
                        <tr>
                          <th className="px-4 py-2.5">Feature Name</th>
                          <th className="px-4 py-2.5">Type</th>
                          <th className="px-4 py-2.5">Description</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-border bg-surface">
                        {selectedModel.features.map((feat) => (
                          <tr key={feat.name}>
                            <td className="px-4 py-2.5 font-mono text-text-primary">
                              {feat.name}
                            </td>
                            <td className="px-4 py-2.5">
                              <StatusBadge variant="neutral" label={feat.type} />
                            </td>
                            <td className="px-4 py-2.5 text-text-muted">
                              {feat.description}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            </section>

            <section className="overflow-hidden rounded-lg border border-border bg-surface">
              <div className="border-b border-border px-5 py-4">
                <SectionHeading
                  title="Model Version History (Demonstration Benchmarks)"
                  description="Illustrative validation metrics computed exclusively on synthetic baseline scenarios."
                />
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-[13px]">
                  <thead className="border-b border-border bg-raised-surface text-[11px] font-semibold uppercase text-text-muted">
                    <tr>
                      <th className="px-4 py-2.5">Version</th>
                      <th className="px-4 py-2.5">Evaluation Date</th>
                      <th className="px-4 py-2.5">Dataset Summary</th>
                      <th className="px-4 py-2.5">Illustrative AUC</th>
                      <th className="px-4 py-2.5">Illustrative F1</th>
                      <th className="px-4 py-2.5">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {selectedModel.versionHistory.map((ver) => (
                      <tr key={ver.version}>
                        <td className="px-4 py-3 font-mono font-medium text-accent-forest">
                          {ver.version}
                        </td>
                        <td className="px-4 py-3 font-mono text-[12px] text-text-muted">
                          {ver.evaluatedAt}
                        </td>
                        <td className="px-4 py-3 text-text-primary">
                          {ver.datasetSummary}
                        </td>
                        <td className="px-4 py-3 font-mono text-text-primary">
                          {ver.illustrativeAuc.toFixed(2)}{' '}
                          <span className="font-sans text-[11px] text-text-muted">
                            (Demo)
                          </span>
                        </td>
                        <td className="px-4 py-3 font-mono text-text-primary">
                          {ver.illustrativeF1.toFixed(2)}{' '}
                          <span className="font-sans text-[11px] text-text-muted">
                            (Demo)
                          </span>
                        </td>
                        <td className="px-4 py-3">
                          <StatusBadge
                            variant={
                              ver.status === 'Candidate (Demo)'
                                ? 'info'
                                : ver.status === 'Benchmark (Demo)'
                                  ? 'warning'
                                  : 'neutral'
                            }
                            label={ver.status}
                            showDot
                          />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </div>
        ) : null}
      </div>
    </PageContainer>
  );
}
