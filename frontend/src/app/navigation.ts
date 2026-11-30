import {
  Activity,
  BarChart3,
  ClipboardList,
  FlaskConical,
  LayoutDashboard,
  Monitor,
  Plug,
  Radar,
  Settings,
  ShieldAlert,
  type LucideIcon,
} from 'lucide-react';

export type NavigationGroupId =
  | 'operations'
  | 'intelligence'
  | 'governance'
  | 'configuration';

export interface NavigationItemConfig {
  id: string;
  label: string;
  path: string;
  group: NavigationGroupId;
  groupLabel: string;
  description: string;
  icon: LucideIcon;
}

export interface NavigationGroupConfig {
  id: NavigationGroupId;
  label: string;
  items: readonly NavigationItemConfig[];
}

export const NAVIGATION_ITEMS: readonly NavigationItemConfig[] = [
  {
    id: 'overview',
    label: 'Fleet Overview',
    path: '/overview',
    group: 'operations',
    groupLabel: 'Operations',
    description:
      'Operational workspace status, integration readiness, and fleet posture summary.',
    icon: LayoutDashboard,
  },
  {
    id: 'devices',
    label: 'Device Inventory',
    path: '/devices',
    group: 'operations',
    groupLabel: 'Operations',
    description:
      'Managed Windows endpoints synchronized from Microsoft Intune.',
    icon: Monitor,
  },
  {
    id: 'predictions',
    label: 'Prediction Centre',
    path: '/predictions',
    group: 'operations',
    groupLabel: 'Operations',
    description:
      'Patch failure risk assessments and per-device SHAP feature explanations.',
    icon: Radar,
  },
  {
    id: 'remediation',
    label: 'Remediation Centre',
    path: '/remediation',
    group: 'operations',
    groupLabel: 'Operations',
    description:
      'Human-reviewed remediation proposals, approval queues, and verification logs.',
    icon: ShieldAlert,
  },
  {
    id: 'models',
    label: 'Model Laboratory',
    path: '/models',
    group: 'intelligence',
    groupLabel: 'Intelligence',
    description:
      'Model registry, training runs, evaluation benchmarks, and experiment comparisons.',
    icon: FlaskConical,
  },
  {
    id: 'model-monitoring',
    label: 'Model Monitoring',
    path: '/model-monitoring',
    group: 'intelligence',
    groupLabel: 'Intelligence',
    description:
      'Production prediction stability, feature drift indicators, and calibration tracking.',
    icon: Activity,
  },
  {
    id: 'analytics',
    label: 'Analytics',
    path: '/analytics',
    group: 'intelligence',
    groupLabel: 'Intelligence',
    description:
      'Historical patch outcomes, failure patterns, and analytical reporting links.',
    icon: BarChart3,
  },
  {
    id: 'audit',
    label: 'Audit Centre',
    path: '/audit',
    group: 'governance',
    groupLabel: 'Governance',
    description:
      'Immutable record of remediation approvals, executions, and configuration changes.',
    icon: ClipboardList,
  },
  {
    id: 'integrations',
    label: 'Integrations',
    path: '/integrations',
    group: 'configuration',
    groupLabel: 'Configuration',
    description:
      'Microsoft Graph API and Intune tenant connection configuration.',
    icon: Plug,
  },
  {
    id: 'settings',
    label: 'Settings',
    path: '/settings',
    group: 'configuration',
    groupLabel: 'Configuration',
    description:
      'Workspace preferences, API endpoint target, and operational defaults.',
    icon: Settings,
  },
] as const;

const GROUP_ORDER: readonly { id: NavigationGroupId; label: string }[] = [
  { id: 'operations', label: 'Operations' },
  { id: 'intelligence', label: 'Intelligence' },
  { id: 'governance', label: 'Governance' },
  { id: 'configuration', label: 'Configuration' },
];

export const NAVIGATION_GROUPS: readonly NavigationGroupConfig[] =
  GROUP_ORDER.map((group) => ({
    id: group.id,
    label: group.label,
    items: NAVIGATION_ITEMS.filter((item) => item.group === group.id),
  }));

export function findNavigationItemByPath(
  pathname: string,
): NavigationItemConfig | undefined {
  return NAVIGATION_ITEMS.find(
    (item) => pathname === item.path || pathname.startsWith(`${item.path}/`),
  );
}
