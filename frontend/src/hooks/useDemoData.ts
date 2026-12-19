import { useQuery } from '@tanstack/react-query';
import { useDemoContext } from '@/app/DemoContext';
import {
  computeFleetSummaryMetrics,
  DEMO_DEVICE_PATCH_RECORDS,
  DEMO_DEVICES,
  DEMO_INTEGRATION_STATUS,
  DEMO_MODEL_MONITORING,
  DEMO_MODELS,
  DEMO_PATCHES,
  DEMO_PREDICTIONS,
  getComplianceTrendByRange,
  getFailureCategoryBreakdown,
  getHealthTrendByRange,
  getOsDistribution,
  getUpdateOutcomeBreakdown,
  GLOBAL_ILLUSTRATIVE_RISK_FACTORS,
  MONTHLY_FAILURE_TRENDS,
  type TimeRangeFilter,
} from '@/data/demo';

// Data-access hooks flow through TanStack Query so future FastAPI endpoints
// can replace queryFn implementations cleanly without altering page components.

export function useDemoDevicesQuery() {
  return useQuery({
    queryKey: ['demo', 'devices'],
    queryFn: async () => DEMO_DEVICES,
    staleTime: Infinity,
  });
}

export function useDemoPatchesQuery() {
  return useQuery({
    queryKey: ['demo', 'patches'],
    queryFn: async () => ({
      patches: DEMO_PATCHES,
      records: DEMO_DEVICE_PATCH_RECORDS,
    }),
    staleTime: Infinity,
  });
}

export function useDemoPredictionsQuery() {
  return useQuery({
    queryKey: ['demo', 'predictions'],
    queryFn: async () => ({
      predictions: DEMO_PREDICTIONS,
      globalFactors: GLOBAL_ILLUSTRATIVE_RISK_FACTORS,
      failureCategories: getFailureCategoryBreakdown(DEMO_PREDICTIONS),
    }),
    staleTime: Infinity,
  });
}

export function useDemoModelsQuery() {
  return useQuery({
    queryKey: ['demo', 'models'],
    queryFn: async () => DEMO_MODELS,
    staleTime: Infinity,
  });
}

export function useDemoModelMonitoringQuery() {
  return useQuery({
    queryKey: ['demo', 'model-monitoring'],
    queryFn: async () => DEMO_MODEL_MONITORING,
    staleTime: Infinity,
  });
}

export function useDemoAnalyticsQuery(range: TimeRangeFilter) {
  return useQuery({
    queryKey: ['demo', 'analytics', range],
    queryFn: async () => ({
      complianceTrend: getComplianceTrendByRange(range),
      monthlyFailures: MONTHLY_FAILURE_TRENDS,
      healthTrend: getHealthTrendByRange(range),
      osDistribution: getOsDistribution(DEMO_DEVICES),
      updateOutcomes: getUpdateOutcomeBreakdown(
        DEMO_PATCHES,
        DEMO_DEVICE_PATCH_RECORDS,
      ),
      failureCategories: getFailureCategoryBreakdown(DEMO_PREDICTIONS),
    }),
    staleTime: Infinity,
  });
}

export function useDemoIntegrationQuery() {
  return useQuery({
    queryKey: ['demo', 'integration', 'intune'],
    queryFn: async () => DEMO_INTEGRATION_STATUS,
    staleTime: Infinity,
  });
}

export function useDemoFleetSummary() {
  const { remediations } = useDemoContext();
  const metrics = computeFleetSummaryMetrics(
    DEMO_DEVICES,
    DEMO_DEVICE_PATCH_RECORDS,
    remediations,
  );
  return {
    metrics,
    devices: DEMO_DEVICES,
    patchRecords: DEMO_DEVICE_PATCH_RECORDS,
    patches: DEMO_PATCHES,
    predictions: DEMO_PREDICTIONS,
    remediations,
  };
}
