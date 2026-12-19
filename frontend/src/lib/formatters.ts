export function formatTimestampUtc(isoTimestamp: string): string {
  const date = new Date(isoTimestamp);
  if (Number.isNaN(date.getTime())) {
    return isoTimestamp;
  }
  const year = date.getUTCFullYear();
  const month = String(date.getUTCMonth() + 1).padStart(2, '0');
  const day = String(date.getUTCDate()).padStart(2, '0');
  const hours = String(date.getUTCHours()).padStart(2, '0');
  const minutes = String(date.getUTCMinutes()).padStart(2, '0');
  return `${year}-${month}-${day} ${hours}:${minutes} UTC`;
}

export function formatShortDeviceId(deviceId: string): string {
  if (deviceId.length <= 13) {
    return deviceId;
  }
  return `${deviceId.slice(0, 8)}...${deviceId.slice(-4)}`;
}

export function formatPercent(value: number, decimals = 1): string {
  return `${value.toFixed(decimals)}%`;
}

export function riskLabel(level: 'high' | 'medium' | 'low'): string {
  if (level === 'high') return 'High risk';
  if (level === 'medium') return 'Medium risk';
  return 'Low risk';
}

export function complianceLabel(state: 'compliant' | 'non_compliant' | 'pending'): string {
  if (state === 'compliant') return 'Compliant';
  if (state === 'non_compliant') return 'Non-compliant';
  return 'Pending';
}

export function healthLabel(state: 'healthy' | 'degraded' | 'critical'): string {
  if (state === 'healthy') return 'Healthy';
  if (state === 'degraded') return 'Degraded';
  return 'Critical';
}
