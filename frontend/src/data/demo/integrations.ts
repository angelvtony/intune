import type { DemoIntegrationStatus, DemoNotification, DemoWorkspaceSettings } from '@/data/demo/types';

export const DEMO_INTEGRATION_STATUS: DemoIntegrationStatus = {
  provider: 'Microsoft Intune (Microsoft Graph API)',
  status: 'DEMO MODE',
  tenantDisplay: 'Not configured — Demo dataset active',
  lastSyncDisplay: 'Never synchronized (No live Microsoft Graph session)',
  syncSourceLabel: 'Local deterministic demonstration dataset (24 Windows endpoints)',
  permissions: [
    {
      scope: 'DeviceManagementManagedDevices.Read.All',
      type: 'Application',
      purpose: 'Read Intune-managed Windows device hardware, OS build, and check-in metadata.',
      consentStatus: 'Not configured',
    },
    {
      scope: 'DeviceManagementConfiguration.Read.All',
      type: 'Application',
      purpose: 'Read Windows Update for Business rings, feature update profiles, and compliance policies.',
      consentStatus: 'Not configured',
    },
    {
      scope: 'DeviceManagementManagedDevices.PrivilegedOperations.All',
      type: 'Application',
      purpose: 'Dispatch explicitly human-approved remediation scripts or device sync/restart actions.',
      consentStatus: 'Not configured',
    },
  ],
  setupSteps: [
    'Register an application in Microsoft Entra ID within your target Microsoft 365 tenant.',
    'Grant application API permissions for Microsoft Graph Intune endpoints and obtain tenant admin consent.',
    'Configure AZURE_TENANT_ID, AZURE_CLIENT_ID, and AZURE_CLIENT_SECRET exclusively in backend environment variables (never expose secrets in frontend bundles).',
    'Enable backend Graph ingestion adapter sync schedules and switch workspace source mode once live telemetry is validated.',
  ],
};

export const INITIAL_DEMO_SETTINGS: DemoWorkspaceSettings = {
  workspaceName: 'PatchOps Enterprise Demo Workspace',
  environmentLabel: 'Demo Mode (Frontend Presentation)',
  dataSourceMode: 'demo_dataset',
  syncIntervalMinutes: 60,
  defaultTimeRange: '30d',
  tablePageSize: 8,
  compactTableDensity: false,
  highRiskAlertThreshold: 70,
  notifyOnFailedPatch: true,
  requireConfirmationForApproval: true,
};

export const INITIAL_DEMO_NOTIFICATIONS: readonly DemoNotification[] = [
  {
    id: 'notif-001',
    title: '4 remediation approvals awaiting review (Demo)',
    description: 'High-risk endpoints FIN-WS-0142, ENG-LT-0087, HR-WS-0211, and OPS-KIOSK-041 have staged proposals.',
    timestamp: '2026-12-04T13:20:00Z',
    severity: 'warning',
    read: false,
    targetRoute: '/remediation',
  },
  {
    id: 'notif-002',
    title: 'KB5046617 staging failed on FIN-WS-0142 (Demo)',
    description: 'Simulated error 0x80070070 due to 8.4 GB free system storage.',
    timestamp: '2026-12-04T13:10:00Z',
    severity: 'error',
    read: false,
    targetRoute: '/devices',
  },
  {
    id: 'notif-003',
    title: 'Microsoft Intune integration not configured',
    description: 'Currently presenting deterministic demonstration data. No Graph credentials stored.',
    timestamp: '2026-12-04T09:00:00Z',
    severity: 'info',
    read: true,
    targetRoute: '/integrations',
  },
];
