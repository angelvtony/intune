import { Settings } from 'lucide-react';
import { ModulePlaceholder } from '@/components/feedback/ModulePlaceholder';

export interface SettingsPageProps {}

export function SettingsPage(_props: SettingsPageProps) {
  return (
    <ModulePlaceholder
      eyebrow="Configuration"
      title="Settings"
      description="Workspace preferences, governance defaults, and operational configuration."
      statusLabel="Not configured"
      statusVariant="warning"
      icon={Settings}
      emptyTitle="Workspace settings are awaiting backend configuration"
      emptyDescription="Operational preferences, notification thresholds, and role-based access settings will become configurable once the backend API and authentication layers are implemented."
      plannedCapabilities={[
        'Backend API connectivity inspection and synchronization schedule preferences.',
        'Remediation governance rules, approval thresholds, and verification timeouts.',
        'Role-based access controls and operator session settings.',
      ]}
    />
  );
}
