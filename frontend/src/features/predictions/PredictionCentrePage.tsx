import { Radar } from 'lucide-react';
import { ModulePlaceholder } from '@/components/feedback/ModulePlaceholder';
import { LinkButton } from '@/components/ui/LinkButton';

export interface PredictionCentrePageProps {}

export function PredictionCentrePage(_props: PredictionCentrePageProps) {
  return (
    <ModulePlaceholder
      eyebrow="Operations"
      title="Prediction Centre"
      description="Predictive patch failure risk assessments and per-prediction SHAP feature contributions across pending Windows updates."
      statusLabel="Model inactive"
      statusVariant="neutral"
      icon={Radar}
      emptyTitle="No failure predictions generated"
      emptyDescription="Failure probabilities and SHAP explainability breakdowns will appear here after endpoint telemetry is synchronized and an evaluated ML model is deployed."
      emptyDetail="Explainability: SHAP per-prediction feature attributions"
      emptyAction={
        <LinkButton to="/models" variant="secondary">
          View Model Laboratory
        </LinkButton>
      }
      plannedCapabilities={[
        'Filterable prediction queue ranking device-and-KB pairs by model failure probability.',
        'Per-prediction SHAP waterfall and feature contribution breakdown explaining why an update is predicted to fail.',
        'Direct handoff from high-risk predictions into reviewed remediation proposals.',
      ]}
    />
  );
}
