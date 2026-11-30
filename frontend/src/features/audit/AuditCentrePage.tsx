import { ClipboardList } from 'lucide-react';
import { ModulePlaceholder } from '@/components/feedback/ModulePlaceholder';

export interface AuditCentrePageProps {}

export function AuditCentrePage(_props: AuditCentrePageProps) {
  return (
    <ModulePlaceholder
      eyebrow="Governance"
      title="Audit Centre"
      description="Compliance audit trail recording authorization events, remediation approvals, executions, verifications, and configuration updates."
      statusLabel="No audit events"
      statusVariant="neutral"
      icon={ClipboardList}
      emptyTitle="Audit log is currently empty"
      emptyDescription="Security-relevant events—including authentication attempts, remediation approvals, Intune execution outcomes, and integration changes—will be recorded here with actor, timestamp, and target metadata."
      emptyDetail="Retention: Immutable event stream (ISO 8601 UTC timestamps)"
      plannedCapabilities={[
        'Searchable, filterable event table ordered chronologically with actor, action type, target resource, and outcome.',
        'Detailed event inspection showing pre- and post-action state without exposing secrets or tokens.',
        'Compliance export support for governance reviews.',
      ]}
    />
  );
}
