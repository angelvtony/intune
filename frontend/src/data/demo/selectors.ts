import { DEMO_DEVICES } from '@/data/demo/devices';
import { DEMO_DEVICE_PATCH_RECORDS } from '@/data/demo/patches';
import { DEMO_PREDICTIONS } from '@/data/demo/predictions';
import type {
  DemoDevice,
  DemoPatch,
  DemoPrediction,
  DemoRemediationAction,
  DevicePatchRecord,
} from '@/data/demo/types';

export interface FleetSummaryMetrics {
  totalDevices: number;
  compliantDevices: number;
  nonCompliantDevices: number;
  pendingComplianceDevices: number;
  failedPatchInstallations: number;
  highRiskDevices: number;
  mediumRiskDevices: number;
  lowRiskDevices: number;
  pendingRemediations: number;
  approvedRemediations: number;
  completedRemediations: number;
  failedRemediations: number;
  rejectedRemediations: number;
  complianceRatePct: number;
}

export function computeFleetSummaryMetrics(
  devices: readonly DemoDevice[],
  patchRecords: readonly DevicePatchRecord[],
  remediations: readonly DemoRemediationAction[],
): FleetSummaryMetrics {
  const totalDevices = devices.length;
  const compliantDevices = devices.filter((d) => d.patchCompliance === 'compliant').length;
  const nonCompliantDevices = devices.filter((d) => d.patchCompliance === 'non_compliant').length;
  const pendingComplianceDevices = devices.filter((d) => d.patchCompliance === 'pending').length;

  const highRiskDevices = devices.filter((d) => d.riskLevel === 'high').length;
  const mediumRiskDevices = devices.filter((d) => d.riskLevel === 'medium').length;
  const lowRiskDevices = devices.filter((d) => d.riskLevel === 'low').length;

  const failedPatchInstallations = patchRecords.filter(
    (r) => r.outcome === 'failed' || r.outcome === 'rolled_back',
  ).length;

  const pendingRemediations = remediations.filter(
    (r) => r.approvalStatus === 'pending_approval',
  ).length;
  const approvedRemediations = remediations.filter(
    (r) => r.approvalStatus === 'approved',
  ).length;
  const completedRemediations = remediations.filter(
    (r) => r.approvalStatus === 'completed',
  ).length;
  const failedRemediations = remediations.filter(
    (r) => r.approvalStatus === 'failed',
  ).length;
  const rejectedRemediations = remediations.filter(
    (r) => r.approvalStatus === 'rejected',
  ).length;

  const complianceRatePct =
    totalDevices > 0 ? Number(((compliantDevices / totalDevices) * 100).toFixed(1)) : 0;

  return {
    totalDevices,
    compliantDevices,
    nonCompliantDevices,
    pendingComplianceDevices,
    failedPatchInstallations,
    highRiskDevices,
    mediumRiskDevices,
    lowRiskDevices,
    pendingRemediations,
    approvedRemediations,
    completedRemediations,
    failedRemediations,
    rejectedRemediations,
    complianceRatePct,
  };
}

export function getOsDistribution(devices: readonly DemoDevice[]) {
  const map = new Map<
    string,
    { label: string; total: number; compliant: number; nonCompliant: number; pending: number }
  >();

  for (const d of devices) {
    const label = `${d.operatingSystem.replace('Windows ', 'Win ')} ${d.osVersion}`;
    const existing = map.get(label) ?? {
      label,
      total: 0,
      compliant: 0,
      nonCompliant: 0,
      pending: 0,
    };
    existing.total += 1;
    if (d.patchCompliance === 'compliant') existing.compliant += 1;
    else if (d.patchCompliance === 'non_compliant') existing.nonCompliant += 1;
    else existing.pending += 1;
    map.set(label, existing);
  }

  return Array.from(map.values()).sort((a, b) => b.total - a.total);
}

export function getUpdateOutcomeBreakdown(
  patches: readonly DemoPatch[],
  records: readonly DevicePatchRecord[],
) {
  return patches
    .map((patch) => {
      const matching = records.filter((r) => r.kbNumber === patch.kbNumber);
      const installed = matching.filter((r) => r.outcome === 'installed').length;
      const failed = matching.filter(
        (r) => r.outcome === 'failed' || r.outcome === 'rolled_back',
      ).length;
      const pending = matching.filter((r) => r.outcome === 'pending').length;
      return {
        kbNumber: patch.kbNumber,
        title: patch.title,
        installed,
        failed,
        pending,
        total: matching.length,
      };
    })
    .filter((item) => item.total > 0);
}

export function getFailureCategoryBreakdown(predictions: readonly DemoPrediction[]) {
  const counts = new Map<string, number>();
  for (const pred of predictions) {
    if (pred.riskLevel === 'low') continue;
    counts.set(pred.predictedCategory, (counts.get(pred.predictedCategory) ?? 0) + 1);
  }
  return Array.from(counts.entries())
    .map(([name, value]) => ({ name, value }))
    .sort((a, b) => b.value - a.value);
}

export function getDevicePatchHistory(deviceId: string): readonly DevicePatchRecord[] {
  return DEMO_DEVICE_PATCH_RECORDS.filter((record) => record.deviceId === deviceId);
}

export function getPredictionForDevice(deviceId: string): DemoPrediction | undefined {
  return DEMO_PREDICTIONS.find((pred) => pred.deviceId === deviceId);
}

export function getDeviceById(deviceId: string): DemoDevice | undefined {
  return DEMO_DEVICES.find((d) => d.deviceId === deviceId);
}
