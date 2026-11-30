import { BarChart3 } from 'lucide-react';
import { ModulePlaceholder } from '@/components/feedback/ModulePlaceholder';

export interface AnalyticsPageProps {}

export function AnalyticsPage(_props: AnalyticsPageProps) {
  return (
    <ModulePlaceholder
      eyebrow="Intelligence"
      title="Analytics"
      description="Historical patch failure trends, KB-level failure breakdowns, and Power BI reporting integration."
      statusLabel="No dataset"
      statusVariant="neutral"
      icon={BarChart3}
      emptyTitle="No patch analytics data available"
      emptyDescription="Operational trend visualizations and Power BI analytical reporting links will populate once historical update outcomes are collected from connected Intune tenants."
      emptyDetail="Operational charts: Recharts · Deep reporting: Power BI"
      plannedCapabilities={[
        'Update failure breakdowns by KB article, Windows build version, and hardware or policy cohort.',
        'Time-series patch compliance and remediation effectiveness trends built with Recharts.',
        'Export and deep-dive analytical reporting links for Power BI workspaces.',
      ]}
    />
  );
}
