import type { ReactNode } from 'react';
import type { LucideIcon } from 'lucide-react';
import { cn } from '@/lib/cn';

export interface EmptyStateProps {
  icon: LucideIcon;
  title: string;
  description: string;
  detail?: string;
  action?: ReactNode;
  className?: string;
}

export function EmptyState({
  icon: Icon,
  title,
  description,
  detail,
  action,
  className,
}: EmptyStateProps) {
  return (
    <section
      className={cn(
        'flex flex-col items-center justify-center rounded-lg border border-border bg-surface px-6 py-12 text-center',
        className,
      )}
    >
      <div className="flex h-12 w-12 items-center justify-center rounded-lg border border-border bg-raised-surface text-text-muted">
        <Icon className="h-6 w-6" aria-hidden="true" />
      </div>

      <h2 className="mt-4 text-[16px] font-semibold leading-[1.4] text-text-primary">
        {title}
      </h2>

      <p className="mt-2 max-w-[460px] text-[14px] leading-[1.55] text-text-muted">
        {description}
      </p>

      {detail ? (
        <p className="mt-3 rounded-sm border border-border bg-raised-surface px-2.5 py-1 font-mono text-[12px] text-text-muted">
          {detail}
        </p>
      ) : null}

      {action ? <div className="mt-6">{action}</div> : null}
    </section>
  );
}
