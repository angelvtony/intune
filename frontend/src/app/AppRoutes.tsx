import { Navigate, Route, Routes } from 'react-router-dom';
import { AppShell } from '@/components/layout/AppShell';
import { AnalyticsPage } from '@/features/analytics/AnalyticsPage';
import { AuditCentrePage } from '@/features/audit/AuditCentrePage';
import { DeviceInventoryPage } from '@/features/devices/DeviceInventoryPage';
import { IntegrationsPage } from '@/features/integrations/IntegrationsPage';
import { ModelLaboratoryPage } from '@/features/models/ModelLaboratoryPage';
import { ModelMonitoringPage } from '@/features/monitoring/ModelMonitoringPage';
import { FleetOverviewPage } from '@/features/overview/FleetOverviewPage';
import { PredictionCentrePage } from '@/features/predictions/PredictionCentrePage';
import { RemediationCentrePage } from '@/features/remediation/RemediationCentrePage';
import { SettingsPage } from '@/features/settings/SettingsPage';

export interface AppRoutesProps {}

export function AppRoutes(_props: AppRoutesProps) {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route path="/" element={<Navigate to="/overview" replace />} />
        <Route path="/overview" element={<FleetOverviewPage />} />
        <Route path="/devices" element={<DeviceInventoryPage />} />
        <Route path="/predictions" element={<PredictionCentrePage />} />
        <Route path="/remediation" element={<RemediationCentrePage />} />
        <Route path="/models" element={<ModelLaboratoryPage />} />
        <Route path="/model-monitoring" element={<ModelMonitoringPage />} />
        <Route path="/analytics" element={<AnalyticsPage />} />
        <Route path="/audit" element={<AuditCentrePage />} />
        <Route path="/integrations" element={<IntegrationsPage />} />
        <Route path="/settings" element={<SettingsPage />} />
        <Route path="*" element={<Navigate to="/overview" replace />} />
      </Route>
    </Routes>
  );
}
