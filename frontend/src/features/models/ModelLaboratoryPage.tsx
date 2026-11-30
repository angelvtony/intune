import { FlaskConical } from 'lucide-react';
import { ModulePlaceholder } from '@/components/feedback/ModulePlaceholder';

export interface ModelLaboratoryPageProps {}

export function ModelLaboratoryPage(_props: ModelLaboratoryPageProps) {
  return (
    <ModulePlaceholder
      eyebrow="Intelligence"
      title="Model Laboratory"
      description="Trained model registry, held-out evaluation benchmarks, feature pipeline documentation, and experiment history."
      statusLabel="No models registered"
      statusVariant="neutral"
      icon={FlaskConical}
      emptyTitle="No trained models registered"
      emptyDescription="Versioned patch failure models, held-out evaluation metrics (ROC-AUC, precision, recall, F1), and candidate comparisons between gradient-boosted tree architectures will appear here."
      emptyDetail="Candidates: scikit-learn baseline · XGBoost / LightGBM (pending benchmark)"
      plannedCapabilities={[
        'Versioned model registry with training date, dataset description, feature schema, and held-out evaluation metrics.',
        'Experiment comparison table for benchmarking candidate model families without fabricated or placeholder metrics.',
        'Documentation of feature engineering assumptions, known limitations, and promotion status.',
      ]}
    />
  );
}
