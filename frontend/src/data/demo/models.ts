import type { DemoModelMonitoringData, DemoModelRecord } from '@/data/demo/types';

// Demonstration ML model records — explicitly synthetic placeholders, NOT trained/deployed production models.
export const DEMO_MODELS: readonly DemoModelRecord[] = [
  {
    id: 'model-xgb-demo',
    name: 'PatchFail-XGB-Demo',
    version: 'v0.4.0-demo',
    modelType: 'Gradient Boosted Trees (XGBoost — Demonstration Record)',
    trainingDatasetDescription:
      'Synthetic 12-month demonstration Windows endpoint telemetry profile (24 endpoints, simulated update events). Not trained on live customer Intune data.',
    lastEvaluationDate: '2026-12-01T10:00:00Z',
    status: 'Candidate (Demo)',
    isActiveDemoReference: true,
    features: [
      {
        name: 'free_disk_gb',
        type: 'numeric',
        description: 'Available free space on system OS volume in GB prior to update download.',
        illustrativeImportance: 0.31,
      },
      {
        name: 'pending_reboot_days',
        type: 'numeric',
        description: 'Days elapsed since Windows flagged a pending servicing reboot.',
        illustrativeImportance: 0.24,
      },
      {
        name: 'prior_kb_failures_30d',
        type: 'numeric',
        description: 'Count of failed or rolled-back Windows update installations in trailing 30 days.',
        illustrativeImportance: 0.19,
      },
      {
        name: 'cbs_corruption_signal',
        type: 'boolean',
        description: 'Prior TrustedInstaller / CBS component store integrity warning flag.',
        illustrativeImportance: 0.15,
      },
      {
        name: 'uptime_days',
        type: 'numeric',
        description: 'Continuous endpoint uptime in days at patch staging start.',
        illustrativeImportance: 0.11,
      },
    ],
    versionHistory: [
      {
        version: 'v0.4.0-demo',
        evaluatedAt: '2026-12-01',
        datasetSummary: 'Synthetic Windows 10/11 + Server validation sample (Demo)',
        illustrativeAuc: 0.87,
        illustrativeF1: 0.81,
        status: 'Candidate (Demo)',
      },
      {
        version: 'v0.3.1-demo',
        evaluatedAt: '2026-11-10',
        datasetSummary: 'Synthetic Q4 pre-pilot benchmark (Demo)',
        illustrativeAuc: 0.84,
        illustrativeF1: 0.78,
        status: 'Archived (Demo)',
      },
      {
        version: 'v0.2.0-demo',
        evaluatedAt: '2026-10-05',
        datasetSummary: 'Initial synthetic baseline calibration run (Demo)',
        illustrativeAuc: 0.79,
        illustrativeF1: 0.73,
        status: 'Archived (Demo)',
      },
    ],
  },
  {
    id: 'model-lgbm-demo',
    name: 'PatchFail-LGBM-Demo',
    version: 'v0.5.0-demo',
    modelType: 'LightGBM Classifier (Demonstration Record)',
    trainingDatasetDescription:
      'Alternative leaf-wise gradient boosting demonstration configuration for latency benchmarking on synthetic telemetry.',
    lastEvaluationDate: '2026-11-28T14:30:00Z',
    status: 'Benchmark (Demo)',
    isActiveDemoReference: false,
    features: [
      {
        name: 'free_disk_gb',
        type: 'numeric',
        description: 'Available system drive space in GB.',
        illustrativeImportance: 0.29,
      },
      {
        name: 'pending_reboot_days',
        type: 'numeric',
        description: 'Pending servicing reboot age.',
        illustrativeImportance: 0.25,
      },
      {
        name: 'prior_kb_failures_30d',
        type: 'numeric',
        description: 'Trailing 30-day failed patch attempts.',
        illustrativeImportance: 0.21,
      },
      {
        name: 'do_peer_timeout_rate',
        type: 'numeric',
        description: 'Delivery Optimization download retry ratio.',
        illustrativeImportance: 0.14,
      },
      {
        name: 'os_version_tier',
        type: 'categorical',
        description: 'Target Windows release channel (24H2 / 23H2 / 22H2 / Server 2022).',
        illustrativeImportance: 0.11,
      },
    ],
    versionHistory: [
      {
        version: 'v0.5.0-demo',
        evaluatedAt: '2026-11-28',
        datasetSummary: 'Synthetic leaf-wise benchmark comparison (Demo)',
        illustrativeAuc: 0.86,
        illustrativeF1: 0.80,
        status: 'Benchmark (Demo)',
      },
    ],
  },
  {
    id: 'model-logreg-demo',
    name: 'Baseline-LogReg-Demo',
    version: 'v0.2.0-demo',
    modelType: 'Regularized Logistic Regression (Baseline Reference)',
    trainingDatasetDescription:
      'Interpretable linear baseline reference used to compare against non-linear gradient-boosted demonstration records.',
    lastEvaluationDate: '2026-11-15T09:00:00Z',
    status: 'Archived (Demo)',
    isActiveDemoReference: false,
    features: [
      {
        name: 'free_disk_gb',
        type: 'numeric',
        description: 'Available free disk space (standardized).',
        illustrativeImportance: 0.36,
      },
      {
        name: 'pending_reboot',
        type: 'boolean',
        description: 'Binary pending reboot indicator.',
        illustrativeImportance: 0.33,
      },
      {
        name: 'prior_kb_failures_30d',
        type: 'numeric',
        description: 'Previous update failure count.',
        illustrativeImportance: 0.31,
      },
    ],
    versionHistory: [
      {
        version: 'v0.2.0-demo',
        evaluatedAt: '2026-11-15',
        datasetSummary: 'Linear baseline synthetic comparison (Demo)',
        illustrativeAuc: 0.76,
        illustrativeF1: 0.69,
        status: 'Archived (Demo)',
      },
    ],
  },
];

export const DEMO_MODEL_MONITORING: DemoModelMonitoringData = {
  referenceModelName: 'PatchFail-XGB-Demo',
  referenceModelVersion: 'v0.4.0-demo',
  illustrativePrecision: 0.83,
  illustrativeRecall: 0.79,
  illustrativeF1: 0.81,
  evaluationSampleSize: 24,
  lastEvaluatedAt: '2026-12-01T10:00:00Z',
  trendSeries: [
    { period: 'Wk 1', illustrativePrecision: 0.85, illustrativeRecall: 0.82, illustrativeF1: 0.83, illustrativePsi: 0.06, thresholdPsi: 0.20 },
    { period: 'Wk 2', illustrativePrecision: 0.84, illustrativeRecall: 0.81, illustrativeF1: 0.82, illustrativePsi: 0.08, thresholdPsi: 0.20 },
    { period: 'Wk 3', illustrativePrecision: 0.84, illustrativeRecall: 0.80, illustrativeF1: 0.82, illustrativePsi: 0.11, thresholdPsi: 0.20 },
    { period: 'Wk 4', illustrativePrecision: 0.82, illustrativeRecall: 0.80, illustrativeF1: 0.81, illustrativePsi: 0.14, thresholdPsi: 0.20 },
    { period: 'Wk 5', illustrativePrecision: 0.83, illustrativeRecall: 0.79, illustrativeF1: 0.81, illustrativePsi: 0.12, thresholdPsi: 0.20 },
    { period: 'Wk 6', illustrativePrecision: 0.83, illustrativeRecall: 0.79, illustrativeF1: 0.81, illustrativePsi: 0.13, thresholdPsi: 0.20 },
  ],
  predictionDistribution: [
    { bucket: '0-20%', highRiskCount: 0, mediumRiskCount: 0, lowRiskCount: 4 },
    { bucket: '21-40%', highRiskCount: 0, mediumRiskCount: 1, lowRiskCount: 7 },
    { bucket: '41-60%', highRiskCount: 0, mediumRiskCount: 5, lowRiskCount: 0 },
    { bucket: '61-80%', highRiskCount: 2, mediumRiskCount: 2, lowRiskCount: 0 },
    { bucket: '81-100%', highRiskCount: 3, mediumRiskCount: 0, lowRiskCount: 0 },
  ],
  healthIndicators: [
    {
      id: 'ind-psi',
      metric: 'Feature Drift PSI (Illustrative)',
      valueLabel: '0.13 (Demo)',
      status: 'success',
      statusText: 'Within demo baseline',
      note: 'Synthetic PSI remains below 0.20 illustrative threshold. No real production drift monitored.',
    },
    {
      id: 'ind-calib',
      metric: 'Probability Calibration Gap (Illustrative)',
      valueLabel: '0.04 (Demo)',
      status: 'info',
      statusText: 'Demo benchmark',
      note: 'Simulated reliability gap computed on synthetic demo records only.',
    },
    {
      id: 'ind-missing',
      metric: 'Null Feature Completeness (Illustrative)',
      valueLabel: '99.2% (Demo)',
      status: 'success',
      statusText: 'Complete sample',
      note: 'Demo telemetry inputs populated without real Intune ingestion.',
    },
    {
      id: 'ind-status',
      metric: 'Live Production Serving',
      valueLabel: 'Disabled',
      status: 'warning',
      statusText: 'Demo mode only',
      note: 'Awaiting trained backend artifact & Intune Graph telemetry connection.',
    },
  ],
};
