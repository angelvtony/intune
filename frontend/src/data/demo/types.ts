export type TimeRangeFilter = '7d' | '30d' | '90d';

export type ComplianceState = 'compliant' | 'non_compliant' | 'pending';
export type RiskLevel = 'high' | 'medium' | 'low';
export type DeviceHealthState = 'healthy' | 'degraded' | 'critical';
export type PatchInstallOutcome = 'installed' | 'failed' | 'pending' | 'rolled_back';

export interface DemoDevice {
  id: string;
  deviceName: string;
  deviceId: string;
  entraDeviceId: string;
  serialNumber: string;
  operatingSystem: string;
  osVersion: string;
  osBuild: string;
  updateRing: string;
  department: string;
  lastCheckIn: string;
  patchCompliance: ComplianceState;
  riskLevel: RiskLevel;
  illustrativeRiskScore: number;
  failedUpdatesCount: number;
  healthStatus: DeviceHealthState;
  freeDiskGb: number;
  pendingReboot: boolean;
  uptimeDays: number;
}

export interface DemoPatch {
  kbNumber: string;
  title: string;
  category: 'Cumulative Update' | 'Security Update' | '.NET Runtime' | 'Servicing Stack' | 'Defender Platform';
  severity: 'Critical' | 'Important' | 'Moderate';
  releaseDate: string;
  targetOsSummary: string;
  illustrativeFailureRatePct: number;
  primaryFailureCategory: string;
}

export interface DevicePatchRecord {
  id: string;
  deviceId: string;
  deviceName: string;
  kbNumber: string;
  updateTitle: string;
  outcome: PatchInstallOutcome;
  errorCode: string | null;
  failureReason: string | null;
  timestamp: string;
}

export interface ShapFeatureContribution {
  feature: string;
  valueLabel: string;
  contribution: number;
}

export interface DemoPrediction {
  id: string;
  deviceId: string;
  deviceName: string;
  operatingSystem: string;
  osVersion: string;
  targetKb: string;
  riskLevel: RiskLevel;
  illustrativeProbability: number;
  predictedCategory:
    | 'Insufficient Disk Space'
    | 'Component Store Corruption'
    | 'Pending Reboot Lock'
    | 'Delivery Optimization Timeout'
    | 'Driver Conflict';
  summaryReason: string;
  topFactors: ShapFeatureContribution[];
  assessedAt: string;
}

export type RemediationApprovalStatus =
  | 'pending_approval'
  | 'approved'
  | 'completed'
  | 'rejected'
  | 'failed';

export interface DemoRemediationAction {
  id: string;
  deviceId: string;
  deviceName: string;
  associatedUpdateKb: string;
  associatedUpdateTitle: string;
  failureReason: string;
  recommendedAction: string;
  scriptPreview: string;
  verificationStep: string;
  riskLevel: RiskLevel;
  approvalStatus: RemediationApprovalStatus;
  createdAt: string;
  reviewedBy: string | null;
  reviewedAt: string | null;
  decisionNote: string | null;
}

export interface DemoModelFeatureInfo {
  name: string;
  type: 'numeric' | 'boolean' | 'categorical';
  description: string;
  illustrativeImportance: number;
}

export interface DemoModelVersionHistory {
  version: string;
  evaluatedAt: string;
  datasetSummary: string;
  illustrativeAuc: number;
  illustrativeF1: number;
  status: 'Candidate (Demo)' | 'Benchmark (Demo)' | 'Archived (Demo)';
}

export interface DemoModelRecord {
  id: string;
  name: string;
  version: string;
  modelType: string;
  trainingDatasetDescription: string;
  lastEvaluationDate: string;
  status: 'Candidate (Demo)' | 'Benchmark (Demo)' | 'Archived (Demo)';
  isActiveDemoReference: boolean;
  features: DemoModelFeatureInfo[];
  versionHistory: DemoModelVersionHistory[];
}

export interface MonitoringTrendPoint {
  period: string;
  illustrativePrecision: number;
  illustrativeRecall: number;
  illustrativeF1: number;
  illustrativePsi: number;
  thresholdPsi: number;
}

export interface PredictionBucketPoint {
  bucket: string;
  highRiskCount: number;
  mediumRiskCount: number;
  lowRiskCount: number;
}

export interface ModelHealthIndicator {
  id: string;
  metric: string;
  valueLabel: string;
  status: 'success' | 'warning' | 'info' | 'neutral';
  statusText: string;
  note: string;
}

export interface DemoModelMonitoringData {
  referenceModelName: string;
  referenceModelVersion: string;
  illustrativePrecision: number;
  illustrativeRecall: number;
  illustrativeF1: number;
  evaluationSampleSize: number;
  lastEvaluatedAt: string;
  trendSeries: MonitoringTrendPoint[];
  predictionDistribution: PredictionBucketPoint[];
  healthIndicators: ModelHealthIndicator[];
}

export interface ComplianceTrendPoint {
  dateLabel: string;
  compliantPct: number;
  nonCompliantPct: number;
  pendingPct: number;
  installedCount: number;
  failedCount: number;
}

export interface MonthlyFailureTrendPoint {
  month: string;
  failures: number;
  installed: number;
  rollbackCount: number;
}

export interface DeviceHealthTrendPoint {
  dateLabel: string;
  healthyCount: number;
  degradedCount: number;
  criticalCount: number;
}

export type AuditEventCategory =
  | 'Remediation'
  | 'Policy & Settings'
  | 'Synchronization'
  | 'Model Governance';

export type AuditOutcome = 'Success' | 'Rejected' | 'Failed' | 'Simulated';

export interface DemoAuditLogEntry {
  id: string;
  timestamp: string;
  actor: string;
  category: AuditEventCategory;
  action: string;
  targetResource: string;
  outcome: AuditOutcome;
  details: string;
  isSimulatedEvent: boolean;
}

export interface RequiredGraphPermission {
  scope: string;
  type: 'Application';
  purpose: string;
  consentStatus: 'Not configured';
}

export interface DemoIntegrationStatus {
  provider: string;
  status: 'NOT CONFIGURED' | 'DEMO MODE';
  tenantDisplay: string;
  lastSyncDisplay: string;
  syncSourceLabel: string;
  permissions: RequiredGraphPermission[];
  setupSteps: string[];
}

export interface DemoWorkspaceSettings {
  workspaceName: string;
  environmentLabel: string;
  dataSourceMode: 'demo_dataset';
  syncIntervalMinutes: 30 | 60 | 240;
  defaultTimeRange: TimeRangeFilter;
  tablePageSize: 8 | 10 | 15;
  compactTableDensity: boolean;
  highRiskAlertThreshold: number;
  notifyOnFailedPatch: boolean;
  requireConfirmationForApproval: boolean;
}

export interface DemoNotification {
  id: string;
  title: string;
  description: string;
  timestamp: string;
  severity: 'error' | 'warning' | 'info' | 'success';
  read: boolean;
  targetRoute: string;
}
