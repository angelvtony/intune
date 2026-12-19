import { AlertCircle, AlertTriangle, CheckCircle2, Info, X } from 'lucide-react';
import { useDemoContext, type DemoToast } from '@/app/DemoContext';
import { cn } from '@/lib/cn';

export interface ToastStackProps {}

const VARIANT_STYLES: Record<
  DemoToast['variant'],
  { iconColor: string; Icon: typeof Info }
> = {
  success: { iconColor: 'text-accent-forest', Icon: CheckCircle2 },
  warning: { iconColor: 'text-warning-amber', Icon: AlertTriangle },
  error: { iconColor: 'text-error-rust', Icon: AlertCircle },
  info: { iconColor: 'text-info-blue', Icon: Info },
};

export function ToastStack(_props: ToastStackProps) {
  const { toasts, dismissToast } = useDemoContext();

  if (toasts.length === 0) {
    return null;
  }

  return (
    <div
      aria-live="polite"
      className="pointer-events-none fixed right-6 top-16 z-50 flex w-[360px] max-w-[calc(100vw-2rem)] flex-col gap-2"
    >
      {toasts.map((toast) => {
        const config = VARIANT_STYLES[toast.variant];
        const Icon = config.Icon;
        return (
          <div
            key={toast.id}
            role="alert"
            className="pointer-events-auto flex items-start gap-3 rounded-lg border border-border bg-raised-surface px-4 py-3"
          >
            <Icon
              className={cn('mt-0.5 h-[18px] w-[18px] shrink-0', config.iconColor)}
              aria-hidden="true"
            />
            <div className="min-w-0 flex-1 space-y-0.5">
              <p className="text-[13px] font-medium text-text-primary">{toast.title}</p>
              <p className="text-[12px] leading-[1.4] text-text-muted">{toast.message}</p>
            </div>
            <button
              type="button"
              onClick={() => dismissToast(toast.id)}
              aria-label="Dismiss notification"
              className="flex h-6 w-6 shrink-0 items-center justify-center rounded text-text-muted hover:bg-text-primary/6 hover:text-text-primary"
            >
              <X className="h-3.5 w-3.5" aria-hidden="true" />
            </button>
          </div>
        );
      })}
    </div>
  );
}
