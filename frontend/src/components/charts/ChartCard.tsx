import type { ReactNode } from 'react';
import { BarChart3 } from 'lucide-react';
import { cn } from '@/lib/cn';

export interface ChartCardProps {
  title: string;
  subtitle?: string;
  badge?: ReactNode;
  action?: ReactNode;
  isEmpty?: boolean;
  emptyMessage?: string;
  heightClassName?: string;
  className?: string;
  children: ReactNode;
}

export function ChartCard({
  title,
  subtitle,
  badge,
  action,
  isEmpty = false,
  emptyMessage = 'No data available for the selected filters.',
  heightClassName = 'h-[260px]',
  className,
  children,
}: ChartCardProps) {
  return (
    <section
      className={cn(
        'flex min-w-0 flex-col rounded-lg border border-border bg-surface p-5',
        className,
      )}
    >
      <div className="mb-4 flex flex-col justify-between gap-2 sm:flex-row sm:items-start">
        <div className="min-w-0 space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <h3 className="text-[16px] font-semibold leading-[1.4] text-text-primary">
              {title}
            </h3>
            {badge}
          </div>
          {subtitle ? (
            <p className="text-[12px] leading-[1.4] text-text-muted">
              {subtitle}
            </p>
          ) : null}
        </div>
        {action ? <div className="shrink-0">{action}</div> : null}
      </div>

      {isEmpty ? (
        <div
          className={cn(
            'flex flex-col items-center justify-center rounded-md border border-dashed border-border bg-raised-surface/40 px-4 text-center',
            heightClassName,
          )}
        >
          <BarChart3 className="h-6 w-6 text-text-muted" aria-hidden="true" />
          <p className="mt-2 max-w-xs text-[13px] text-text-muted">
            {emptyMessage}
          </p>
        </div>
      ) : (
        <div className={cn('w-full min-w-0', heightClassName)}>{children}</div>
      )}
    </section>
  );
}
