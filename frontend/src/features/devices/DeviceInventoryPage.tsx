import { Monitor } from 'lucide-react';
import { ModulePlaceholder } from '@/components/feedback/ModulePlaceholder';
import { LinkButton } from '@/components/ui/LinkButton';

export interface DeviceInventoryPageProps {}

export function DeviceInventoryPage(_props: DeviceInventoryPageProps) {
  return (
    <ModulePlaceholder
      eyebrow="Operations"
      title="Device Inventory"
      description="Managed Windows endpoints synchronized from Microsoft Intune with OS build, patch ring, and update compliance state."
      statusLabel="Not synced"
      statusVariant="neutral"
      icon={Monitor}
      emptyTitle="No managed devices synchronized"
      emptyDescription="The device inventory table will populate once Microsoft Graph integration is configured and Intune device records are ingested."
      emptyDetail="Source: Microsoft Graph · /deviceManagement/managedDevices"
      emptyAction={
        <LinkButton to="/integrations" variant="secondary">
          Configure Integrations
        </LinkButton>
      }
      plannedCapabilities={[
        'Sortable and filterable inventory table with device identifiers, OS version, build number, and Intune sync timestamps.',
        'Per-device inspection drawer showing installed KBs, pending Windows updates, and historical patch outcomes.',
        'Filtering by compliance state, update ring, OS build, and predicted failure risk.',
      ]}
    />
  );
}
