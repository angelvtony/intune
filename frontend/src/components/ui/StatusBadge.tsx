import { cn } from '@/lib/cn';

export type StatusBadgeVariant =
  | 'success'
  | 'warning'
  | 'error'
  | 'info'
  | 'neutral';

export interface StatusBadgeProps {
  variant?: StatusBadgeVariant;
  label: string;
  showDot?: boolean;
  className?: string;
}

const VARIANT_CLASSES: Record<
  StatusBadgeVariant,
  { container: string; dot: string }
> = {
  success: {
    container: 'bg-accent-forest/12 text-accent-forest',
    dot: 'bg-accent-forest',
  },
  warning: {
    container: 'bg-warning-amber/12 text-warning-amber',
    dot: 'bg-warning-amber',
  },
  error: {
    container: 'bg-error-rust/12 text-error-rust',
    dot: 'bg-error-rust',
  },
  info: {
    container: 'bg-info-blue/12 text-info-blue',
    dot: 'bg-info-blue',
  },
  neutral: {
    container: 'bg-text-muted/12 text-text-muted',
    dot: 'bg-text-muted',
  },
};

export function StatusBadge({
  variant = 'neutral',
  label,
  showDot = false,
  className,
}: StatusBadgeProps) {
  const styles = VARIANT_CLASSES[variant];

  return (
    <span
      aria-label={`Status: ${label}`}
      className={cn(
        'inline-flex h-[22px] shrink-0 items-center gap-1.5 whitespace-nowrap rounded-sm px-2 text-[12px] font-medium leading-[1.4]',
        styles.container,
        className,
      )}
    >
      {showDot ? (
        <span
          className={cn('h-1.5 w-1.5 shrink-0 rounded-full', styles.dot)}
          aria-hidden="true"
        />
      ) : null}
      <span>{label}</span>
    </span>
  );
}
