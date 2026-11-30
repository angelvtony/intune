import { Plug } from 'lucide-react';
import { ModulePlaceholder } from '@/components/feedback/ModulePlaceholder';

export interface IntegrationsPageProps {}

export function IntegrationsPage(_props: IntegrationsPageProps) {
  return (
    <ModulePlaceholder
      eyebrow="Configuration"
      title="Integrations"
      description="External service connections for Microsoft Entra ID, Microsoft Graph API, and Microsoft Intune."
      statusLabel="Not connected"
      statusVariant="error"
      icon={Plug}
      emptyTitle="Microsoft Intune integration is not connected"
      emptyDescription="Backend integration services and MSAL authentication are not yet configured in this workspace. Tenant credentials are managed exclusively on the backend via environment variables or a secrets manager."
      emptyDetail="Required scopes (planned): DeviceManagementManagedDevices.Read.All"
      plannedCapabilitiesTitle="Planned integration architecture"
      plannedCapabilities={[
        'Microsoft Entra ID app-only authentication (MSAL) managed server-side with zero credentials stored in the browser.',
        'Microsoft Graph API client for synchronized Windows device inventory and Windows Update compliance reports.',
        'Controlled Intune management action dispatch for explicitly approved remediations.',
      ]}
    />
  );
}
