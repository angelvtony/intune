import { DEMO_DEVICES } from '@/data/demo/devices';
import type { DemoPrediction, ShapFeatureContribution } from '@/data/demo/types';

interface PredictionTemplate {
  targetKb: string;
  predictedCategory: DemoPrediction['predictedCategory'];
  summaryReason: string;
  topFactors: ShapFeatureContribution[];
}

const TEMPLATE_BY_DEVICE_NAME: Record<string, PredictionTemplate> = {
  'FIN-WS-0142': {
    targetKb: 'KB5046617',
    predictedCategory: 'Insufficient Disk Space',
    summaryReason:
      'System volume free space (8.4 GB) is critically below cumulative update staging headroom, paired with a 19-day pending reboot lock.',
    topFactors: [
      { feature: 'free_disk_gb', valueLabel: '8.4 GB', contribution: 0.34 },
      { feature: 'pending_reboot_days', valueLabel: '19 days', contribution: 0.21 },
      { feature: 'prior_kb_failures_30d', valueLabel: '2 failures', contribution: 0.16 },
      { feature: 'update_payload_mb', valueLabel: '1,180 MB', contribution: 0.09 },
      { feature: 'ring_tier', valueLabel: 'Production', contribution: -0.04 },
    ],
  },
  'ENG-LT-0087': {
    targetKb: 'KB5046633',
    predictedCategory: 'Component Store Corruption',
    summaryReason:
      'Repeated servicing checksum mismatches (0x800F081F / 0x80073712) indicate WinSxS component store integrity degradation.',
    topFactors: [
      { feature: 'cbs_corruption_signal', valueLabel: 'true', contribution: 0.31 },
      { feature: 'prior_kb_failures_30d', valueLabel: '2 failures', contribution: 0.22 },
      { feature: 'free_disk_gb', valueLabel: '12.1 GB', contribution: 0.14 },
      { feature: 'pending_reboot', valueLabel: 'true', contribution: 0.11 },
      { feature: 'ssd_health_ok', valueLabel: 'true', contribution: -0.05 },
    ],
  },
  'HR-WS-0211': {
    targetKb: 'KB5046613',
    predictedCategory: 'Insufficient Disk Space',
    summaryReason:
      'Low disk headroom (10.6 GB), SoftwareDistribution lock timeouts, and 23-day uptime drive elevated failure risk on 22H2.',
    topFactors: [
      { feature: 'free_disk_gb', valueLabel: '10.6 GB', contribution: 0.29 },
      { feature: 'uptime_days', valueLabel: '23 days', contribution: 0.20 },
      { feature: 'prior_kb_failures_30d', valueLabel: '2 failures', contribution: 0.17 },
      { feature: 'wuauserv_lock_timeout', valueLabel: 'true', contribution: 0.10 },
      { feature: 'os_version', valueLabel: '22H2', contribution: 0.04 },
    ],
  },
  'SEC-SRV-0019': {
    targetKb: 'KB5046612',
    predictedCategory: 'Pending Reboot Lock',
    summaryReason:
      '31-day continuous uptime and an uncommitted servicing transaction block TrustedInstaller from staging KB5046612.',
    topFactors: [
      { feature: 'uptime_days', valueLabel: '31 days', contribution: 0.32 },
      { feature: 'pending_reboot', valueLabel: 'true', contribution: 0.25 },
      { feature: 'prior_kb_failures_30d', valueLabel: '1 failure', contribution: 0.13 },
      { feature: 'free_disk_gb', valueLabel: '18.2 GB', contribution: 0.06 },
      { feature: 'server_maintenance_ring', valueLabel: 'Ring B', contribution: -0.05 },
    ],
  },
  'OPS-KIOSK-041': {
    targetKb: 'KB5046613',
    predictedCategory: 'Insufficient Disk Space',
    summaryReason:
      'Embedded 128 GB SSD has 7.9 GB free space, falling under minimum extraction threshold for Windows 10 cumulative servicing.',
    topFactors: [
      { feature: 'free_disk_gb', valueLabel: '7.9 GB', contribution: 0.36 },
      { feature: 'uptime_days', valueLabel: '27 days', contribution: 0.18 },
      { feature: 'prior_kb_failures_30d', valueLabel: '1 failure', contribution: 0.14 },
      { feature: 'device_role', valueLabel: 'Kiosk', contribution: 0.07 },
      { feature: 'pending_reboot', valueLabel: 'false', contribution: -0.06 },
    ],
  },
  'FIN-LT-0198': {
    targetKb: 'KB5046617',
    predictedCategory: 'Driver Conflict',
    summaryReason:
      'Recent 24H2 servicing rollback correlates with an outdated VPN filter driver and pending reboot state.',
    topFactors: [
      { feature: 'prior_rollback_count', valueLabel: '1 rollback', contribution: 0.26 },
      { feature: 'pending_reboot', valueLabel: 'true', contribution: 0.16 },
      { feature: 'free_disk_gb', valueLabel: '22.5 GB', contribution: 0.06 },
      { feature: 'uptime_days', valueLabel: '11 days', contribution: 0.05 },
      { feature: 'os_version', valueLabel: '24H2', contribution: -0.04 },
    ],
  },
  'ENG-WS-0115': {
    targetKb: 'KB5046633',
    predictedCategory: 'Delivery Optimization Timeout',
    summaryReason:
      'VPN split-tunnel peer transfer stalls previously interrupted KB5046633 payload acquisition.',
    topFactors: [
      { feature: 'do_peer_timeout_rate', valueLabel: '0.42', contribution: 0.24 },
      { feature: 'prior_kb_failures_30d', valueLabel: '1 failure', contribution: 0.17 },
      { feature: 'free_disk_gb', valueLabel: '24.0 GB', contribution: 0.05 },
      { feature: 'pending_reboot', valueLabel: 'false', contribution: -0.05 },
      { feature: 'uptime_days', valueLabel: '9 days', contribution: 0.03 },
    ],
  },
};

function defaultTemplateForDevice(
  osVersion: string,
  riskLevel: DemoPrediction['riskLevel'],
  freeDiskGb: number,
  pendingReboot: boolean,
  uptimeDays: number,
): PredictionTemplate {
  const targetKb =
    osVersion === '24H2'
      ? 'KB5046617'
      : osVersion === '22H2'
        ? 'KB5046613'
        : osVersion === '21H2'
          ? 'KB5046612'
          : 'KB5046633';

  if (riskLevel === 'medium') {
    return {
      targetKb,
      predictedCategory: pendingReboot
        ? 'Pending Reboot Lock'
        : 'Delivery Optimization Timeout',
      summaryReason: pendingReboot
        ? 'Pending reboot state increases servicing contention risk if maintenance window is skipped.'
        : 'Moderate disk/uptime posture warrants pre-check monitoring before ring enforcement.',
      topFactors: [
        { feature: 'pending_reboot', valueLabel: String(pendingReboot), contribution: pendingReboot ? 0.18 : -0.05 },
        { feature: 'free_disk_gb', valueLabel: `${freeDiskGb.toFixed(1)} GB`, contribution: freeDiskGb < 30 ? 0.11 : -0.08 },
        { feature: 'uptime_days', valueLabel: `${uptimeDays} days`, contribution: 0.09 },
        { feature: 'prior_kb_failures_30d', valueLabel: '0 failures', contribution: -0.10 },
      ],
    };
  }

  return {
    targetKb,
    predictedCategory: 'Pending Reboot Lock',
    summaryReason:
      'Healthy disk headroom, zero recent patch failures, and timely reboot cadence keep predicted failure risk low.',
    topFactors: [
      { feature: 'free_disk_gb', valueLabel: `${freeDiskGb.toFixed(1)} GB`, contribution: -0.22 },
      { feature: 'prior_kb_failures_30d', valueLabel: '0 failures', contribution: -0.18 },
      { feature: 'pending_reboot', valueLabel: 'false', contribution: -0.11 },
      { feature: 'uptime_days', valueLabel: `${uptimeDays} days`, contribution: -0.07 },
    ],
  };
}

export const DEMO_PREDICTIONS: readonly DemoPrediction[] = DEMO_DEVICES.map((device) => {
  const template =
    TEMPLATE_BY_DEVICE_NAME[device.deviceName] ??
    defaultTemplateForDevice(
      device.osVersion,
      device.riskLevel,
      device.freeDiskGb,
      device.pendingReboot,
      device.uptimeDays,
    );

  return {
    id: `pred-${device.id}`,
    deviceId: device.deviceId,
    deviceName: device.deviceName,
    operatingSystem: device.operatingSystem,
    osVersion: device.osVersion,
    targetKb: template.targetKb,
    riskLevel: device.riskLevel,
    illustrativeProbability: Number((device.illustrativeRiskScore / 100).toFixed(2)),
    predictedCategory: template.predictedCategory,
    summaryReason: template.summaryReason,
    topFactors: template.topFactors,
    assessedAt: '2026-12-04T14:55:00Z',
  };
});

export const GLOBAL_ILLUSTRATIVE_RISK_FACTORS: readonly {
  factor: string;
  label: string;
  illustrativeImpact: number;
}[] = [
  { factor: 'free_disk_gb < 15', label: 'Low System Disk Headroom (< 15 GB)', illustrativeImpact: 0.31 },
  { factor: 'pending_reboot_lock', label: 'Uncommitted Pending Reboot State', illustrativeImpact: 0.24 },
  { factor: 'prior_kb_failures_30d', label: 'Prior Update Failures (30d Window)', illustrativeImpact: 0.19 },
  { factor: 'cbs_store_corruption', label: 'WinSxS / CBS Component Store Flag', illustrativeImpact: 0.15 },
  { factor: 'uptime_days > 14', label: 'Extended Endpoint Uptime (> 14d)', illustrativeImpact: 0.11 },
];
