import {
  createContext,
  useCallback,
  useContext,
  useMemo,
  useState,
  type ReactNode,
} from 'react';
import {
  INITIAL_DEMO_AUDIT_LOGS,
  INITIAL_DEMO_NOTIFICATIONS,
  INITIAL_DEMO_REMEDIATIONS,
  INITIAL_DEMO_SETTINGS,
  type DemoAuditLogEntry,
  type DemoNotification,
  type DemoRemediationAction,
  type DemoWorkspaceSettings,
  type TimeRangeFilter,
} from '@/data/demo';

export interface DemoToast {
  id: string;
  title: string;
  message: string;
  variant: 'success' | 'warning' | 'error' | 'info';
}

export interface DemoContextValue {
  remediations: readonly DemoRemediationAction[];
  auditLogs: readonly DemoAuditLogEntry[];
  settings: DemoWorkspaceSettings;
  notifications: readonly DemoNotification[];
  toasts: readonly DemoToast[];
  selectedTimeRange: TimeRangeFilter;
  setSelectedTimeRange: (range: TimeRangeFilter) => void;
  approveRemediation: (id: string, note?: string) => void;
  rejectRemediation: (id: string, note?: string) => void;
  markRemediationCompleted: (id: string) => void;
  updateSettings: (next: Partial<DemoWorkspaceSettings>) => void;
  markNotificationRead: (id: string) => void;
  markAllNotificationsRead: () => void;
  dismissToast: (id: string) => void;
  pushToast: (toast: Omit<DemoToast, 'id'>) => void;
  resetDemoState: () => void;
}

const DemoContext = createContext<DemoContextValue | null>(null);

export interface DemoProviderProps {
  children: ReactNode;
}

export function DemoProvider({ children }: DemoProviderProps) {
  const [remediations, setRemediations] = useState<DemoRemediationAction[]>(() =>
    INITIAL_DEMO_REMEDIATIONS.map((item) => ({ ...item })),
  );
  const [auditLogs, setAuditLogs] = useState<DemoAuditLogEntry[]>(() => [
    ...INITIAL_DEMO_AUDIT_LOGS,
  ]);
  const [settings, setSettings] = useState<DemoWorkspaceSettings>(() => ({
    ...INITIAL_DEMO_SETTINGS,
  }));
  const [notifications, setNotifications] = useState<DemoNotification[]>(() => [
    ...INITIAL_DEMO_NOTIFICATIONS,
  ]);
  const [toasts, setToasts] = useState<DemoToast[]>([]);
  const [selectedTimeRange, setSelectedTimeRange] = useState<TimeRangeFilter>(
    INITIAL_DEMO_SETTINGS.defaultTimeRange,
  );

  const dismissToast = useCallback((id: string) => {
    setToasts((prev) => prev.filter((item) => item.id !== id));
  }, []);

  const pushToast = useCallback((toast: Omit<DemoToast, 'id'>) => {
    const id = `toast-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`;
    setToasts((prev) => [{ id, ...toast }, ...prev].slice(0, 3));
    window.setTimeout(() => {
      setToasts((prev) => prev.filter((item) => item.id !== id));
    }, 5000);
  }, []);

  const appendSimulatedAudit = useCallback(
    (entry: Omit<DemoAuditLogEntry, 'id' | 'timestamp' | 'isSimulatedEvent'>) => {
      const created: DemoAuditLogEntry = {
        ...entry,
        id: `aud-sim-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
        timestamp: new Date().toISOString(),
        isSimulatedEvent: true,
      };
      setAuditLogs((prev) => [created, ...prev]);
    },
    [],
  );

  const approveRemediation = useCallback(
    (id: string, note?: string) => {
      const target = remediations.find((item) => item.id === id);
      if (!target) return;

      const reviewedAt = new Date().toISOString();
      const decisionNote =
        note?.trim() || 'Approved locally in PatchOps Demo Mode (no Intune command sent).';

      setRemediations((prev) =>
        prev.map((item) =>
          item.id === id
            ? {
                ...item,
                approvalStatus: 'approved',
                reviewedBy: 'Admin (Demo Mode)',
                reviewedAt,
                decisionNote,
              }
            : item,
        ),
      );

      appendSimulatedAudit({
        actor: 'Admin (Demo Operator)',
        category: 'Remediation',
        action: `Approved remediation ${target.id} (Demo simulation)`,
        targetResource: `${target.deviceName} · ${target.associatedUpdateKb}`,
        outcome: 'Simulated',
        details: decisionNote,
      });

      pushToast({
        variant: 'success',
        title: `Approved ${target.deviceName} (Demo)`,
        message: `${target.recommendedAction.slice(0, 72)}... Ready for simulated completion.`,
      });
    },
    [remediations, appendSimulatedAudit, pushToast],
  );

  const rejectRemediation = useCallback(
    (id: string, note?: string) => {
      const target = remediations.find((item) => item.id === id);
      if (!target) return;

      const reviewedAt = new Date().toISOString();
      const decisionNote =
        note?.trim() || 'Rejected locally in PatchOps Demo Mode.';

      setRemediations((prev) =>
        prev.map((item) =>
          item.id === id
            ? {
                ...item,
                approvalStatus: 'rejected',
                reviewedBy: 'Admin (Demo Mode)',
                reviewedAt,
                decisionNote,
              }
            : item,
        ),
      );

      appendSimulatedAudit({
        actor: 'Admin (Demo Operator)',
        category: 'Remediation',
        action: `Rejected remediation ${target.id} (Demo simulation)`,
        targetResource: `${target.deviceName} · ${target.associatedUpdateKb}`,
        outcome: 'Rejected',
        details: decisionNote,
      });

      pushToast({
        variant: 'warning',
        title: `Rejected ${target.deviceName} (Demo)`,
        message: `Proposal ${target.id} moved to Rejected in local demo queue.`,
      });
    },
    [remediations, appendSimulatedAudit, pushToast],
  );

  const markRemediationCompleted = useCallback(
    (id: string) => {
      const target = remediations.find((item) => item.id === id);
      if (!target) return;

      const reviewedAt = new Date().toISOString();
      const decisionNote = 'Marked as completed & verified in local Demo Mode.';

      setRemediations((prev) =>
        prev.map((item) =>
          item.id === id
            ? {
                ...item,
                approvalStatus: 'completed',
                reviewedBy: item.reviewedBy ?? 'Admin (Demo Mode)',
                reviewedAt,
                decisionNote,
              }
            : item,
        ),
      );

      appendSimulatedAudit({
        actor: 'Admin (Demo Operator)',
        category: 'Remediation',
        action: `Marked remediation ${target.id} completed (Demo verification)`,
        targetResource: `${target.deviceName} · ${target.associatedUpdateKb}`,
        outcome: 'Simulated',
        details: target.verificationStep,
      });

      pushToast({
        variant: 'info',
        title: `Completed ${target.deviceName} (Demo)`,
        message: `${target.associatedUpdateKb} remediation marked verified in demo state.`,
      });
    },
    [remediations, appendSimulatedAudit, pushToast],
  );

  const updateSettings = useCallback(
    (next: Partial<DemoWorkspaceSettings>) => {
      setSettings((prev) => {
        const updated = { ...prev, ...next };
        if (next.defaultTimeRange) {
          setSelectedTimeRange(next.defaultTimeRange);
        }
        return updated;
      });

      appendSimulatedAudit({
        actor: 'Admin (Demo Operator)',
        category: 'Policy & Settings',
        action: 'Updated workspace demonstration preferences',
        targetResource: 'Workspace Settings (Local)',
        outcome: 'Simulated',
        details: 'Saved display, threshold, and notification preferences in local browser demo state.',
      });

      pushToast({
        variant: 'success',
        title: 'Demo preferences saved',
        message: 'Workspace display and notification thresholds updated locally.',
      });
    },
    [appendSimulatedAudit, pushToast],
  );

  const markNotificationRead = useCallback((id: string) => {
    setNotifications((prev) =>
      prev.map((item) => (item.id === id ? { ...item, read: true } : item)),
    );
  }, []);

  const markAllNotificationsRead = useCallback(() => {
    setNotifications((prev) => prev.map((item) => ({ ...item, read: true })));
  }, []);

  const resetDemoState = useCallback(() => {
    setRemediations(INITIAL_DEMO_REMEDIATIONS.map((item) => ({ ...item })));
    setAuditLogs([...INITIAL_DEMO_AUDIT_LOGS]);
    setSettings({ ...INITIAL_DEMO_SETTINGS });
    setNotifications([...INITIAL_DEMO_NOTIFICATIONS]);
    setSelectedTimeRange(INITIAL_DEMO_SETTINGS.defaultTimeRange);
    pushToast({
      variant: 'info',
      title: 'Demo dataset reset',
      message: 'All simulated approvals, audit entries, and preferences restored to baseline.',
    });
  }, [pushToast]);

  const value = useMemo<DemoContextValue>(
    () => ({
      remediations,
      auditLogs,
      settings,
      notifications,
      toasts,
      selectedTimeRange,
      setSelectedTimeRange,
      approveRemediation,
      rejectRemediation,
      markRemediationCompleted,
      updateSettings,
      markNotificationRead,
      markAllNotificationsRead,
      dismissToast,
      pushToast,
      resetDemoState,
    }),
    [
      remediations,
      auditLogs,
      settings,
      notifications,
      toasts,
      selectedTimeRange,
      approveRemediation,
      rejectRemediation,
      markRemediationCompleted,
      updateSettings,
      markNotificationRead,
      markAllNotificationsRead,
      dismissToast,
      pushToast,
      resetDemoState,
    ],
  );

  return <DemoContext.Provider value={value}>{children}</DemoContext.Provider>;
}

export function useDemoContext(): DemoContextValue {
  const ctx = useContext(DemoContext);
  if (!ctx) {
    throw new Error('useDemoContext must be used within a DemoProvider.');
  }
  return ctx;
}
