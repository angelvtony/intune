import type {
  ComplianceTrendPoint,
  DeviceHealthTrendPoint,
  MonthlyFailureTrendPoint,
  TimeRangeFilter,
} from '@/data/demo/types';

// Deterministic compliance & installation time-series aligned at latest point with the 24-device dataset
// (14 compliant = 58.3%, 7 non_compliant = 29.2%, 3 pending = 12.5%).
const COMPLIANCE_SERIES_90D: readonly ComplianceTrendPoint[] = [
  { dateLabel: 'Sep 12', compliantPct: 75.0, nonCompliantPct: 16.7, pendingPct: 8.3, installedCount: 19, failedCount: 3 },
  { dateLabel: 'Sep 26', compliantPct: 70.8, nonCompliantPct: 20.8, pendingPct: 8.4, installedCount: 21, failedCount: 4 },
  { dateLabel: 'Oct 10', compliantPct: 79.2, nonCompliantPct: 12.5, pendingPct: 8.3, installedCount: 24, failedCount: 2 },
  { dateLabel: 'Oct 24', compliantPct: 75.0, nonCompliantPct: 16.7, pendingPct: 8.3, installedCount: 22, failedCount: 4 },
  { dateLabel: 'Nov 07', compliantPct: 66.7, nonCompliantPct: 20.8, pendingPct: 12.5, installedCount: 20, failedCount: 5 },
  { dateLabel: 'Nov 14', compliantPct: 54.2, nonCompliantPct: 29.2, pendingPct: 16.6, installedCount: 17, failedCount: 7 },
  { dateLabel: 'Nov 21', compliantPct: 58.3, nonCompliantPct: 25.0, pendingPct: 16.7, installedCount: 18, failedCount: 6 },
  { dateLabel: 'Nov 28', compliantPct: 62.5, nonCompliantPct: 25.0, pendingPct: 12.5, installedCount: 19, failedCount: 6 },
  { dateLabel: 'Dec 01', compliantPct: 58.3, nonCompliantPct: 29.2, pendingPct: 12.5, installedCount: 18, failedCount: 7 },
  { dateLabel: 'Dec 03', compliantPct: 54.2, nonCompliantPct: 33.3, pendingPct: 12.5, installedCount: 16, failedCount: 8 },
  { dateLabel: 'Dec 04', compliantPct: 58.3, nonCompliantPct: 29.2, pendingPct: 12.5, installedCount: 17, failedCount: 10 },
];

export const MONTHLY_FAILURE_TRENDS: readonly MonthlyFailureTrendPoint[] = [
  { month: 'Jul', installed: 68, failures: 4, rollbackCount: 1 },
  { month: 'Aug', installed: 71, failures: 5, rollbackCount: 1 },
  { month: 'Sep', installed: 64, failures: 7, rollbackCount: 2 },
  { month: 'Oct', installed: 72, failures: 6, rollbackCount: 1 },
  { month: 'Nov', installed: 59, failures: 12, rollbackCount: 3 },
  { month: 'Dec (MTD)', installed: 17, failures: 10, rollbackCount: 1 },
];

const HEALTH_TREND_90D: readonly DeviceHealthTrendPoint[] = [
  { dateLabel: 'Sep 12', healthyCount: 20, degradedCount: 3, criticalCount: 1 },
  { dateLabel: 'Sep 26', healthyCount: 19, degradedCount: 4, criticalCount: 1 },
  { dateLabel: 'Oct 10', healthyCount: 20, degradedCount: 3, criticalCount: 1 },
  { dateLabel: 'Oct 24', healthyCount: 18, degradedCount: 4, criticalCount: 2 },
  { dateLabel: 'Nov 07', healthyCount: 17, degradedCount: 5, criticalCount: 2 },
  { dateLabel: 'Nov 14', healthyCount: 16, degradedCount: 5, criticalCount: 3 },
  { dateLabel: 'Nov 28', healthyCount: 16, degradedCount: 5, criticalCount: 3 },
  { dateLabel: 'Dec 04', healthyCount: 16, degradedCount: 5, criticalCount: 3 },
];

export function getComplianceTrendByRange(range: TimeRangeFilter): readonly ComplianceTrendPoint[] {
  if (range === '7d') {
    return COMPLIANCE_SERIES_90D.slice(-4);
  }
  if (range === '30d') {
    return COMPLIANCE_SERIES_90D.slice(-7);
  }
  return COMPLIANCE_SERIES_90D;
}

export function getHealthTrendByRange(range: TimeRangeFilter): readonly DeviceHealthTrendPoint[] {
  if (range === '7d') {
    return HEALTH_TREND_90D.slice(-3);
  }
  if (range === '30d') {
    return HEALTH_TREND_90D.slice(-5);
  }
  return HEALTH_TREND_90D;
}
