import type { ReactNode } from 'react';
import { AlertTriangle, Info } from 'lucide-react';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { cn } from '@/lib/cn';

export type DemoBannerVariant = 'info' | 'warning';

export interface DemoBannerProps {
  title: string;
  description: string;
  badgeLabel?: string;
  variant?: DemoBannerVariant;
  action?: ReactNode;
  className?: string;
}

export function DemoBanner({
  title,
  description,
  badgeLabel = 'DEMO DATA',
  variant = 'info',
  action,
  className,
}: DemoBannerProps) {
  const Icon = variant === 'warning' ? AlertTriangle : Info;

  return (
    <div
      role="status"
      className={cn(
        'flex flex-col justify-between gap-3 rounded-lg border border-border border-l-[3px] bg-surface p-4 sm:flex-row sm:items-center',
        variant === 'warning' ? 'border-l-warning-amber' : 'border-l-info-blue',
        className,
      )}
    >
      <div className="flex items-start gap-3">
        <Icon
          className={cn(
            'mt-0.5 h-4 w-4 shrink-0',
            variant === 'warning' ? 'text-warning-amber' : 'text-info-blue',
          )}
          aria-hidden="true"
        />
        <div className="space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <p className="text-[13px] font-medium text-text-primary">{title}</p>
            <StatusBadge
              variant={variant === 'warning' ? 'warning' : 'info'}
              label={badgeLabel}
              showDot
            />
          </div>
          <p className="text-[13px] leading-[1.45] text-text-muted">
            {description}
          </p>
        </div>
      </div>

      {action ? <div className="shrink-0">{action}</div> : null}
    </div>
  );
}
