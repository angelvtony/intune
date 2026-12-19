import { Minus, TrendingDown, TrendingUp } from 'lucide-react';
import { cn } from '@/lib/cn';

export type KpiTrendDirection = 'positive' | 'negative' | 'neutral';

export interface KpiCardProps {
  label: string;
  value: string | number;
  sublabel?: string;
  trendText?: string;
  trendDirection?: KpiTrendDirection;
  valueClassName?: string;
  className?: string;
}

const TREND_CLASSES: Record<KpiTrendDirection, string> = {
  positive: 'text-accent-forest',
  negative: 'text-error-rust',
  neutral: 'text-text-muted',
};

export function KpiCard({
  label,
  value,
  sublabel,
  trendText,
  trendDirection = 'neutral',
  valueClassName,
  className,
}: KpiCardProps) {
  const TrendIcon =
    trendDirection === 'positive'
      ? TrendingUp
      : trendDirection === 'negative'
        ? TrendingDown
        : Minus;

  return (
    <div
      className={cn(
        'flex flex-col justify-between rounded-lg border border-border bg-surface p-5',
        className,
      )}
    >
      <div className="space-y-2">
        <p className="text-[12px] font-medium uppercase leading-[1.4] tracking-[0.3px] text-text-muted">
          {label}
        </p>
        <p
          className={cn(
            'font-mono text-[28px] font-bold leading-[1.1] tracking-[-0.5px] text-text-primary',
            valueClassName,
          )}
        >
          {value}
        </p>
      </div>

      {trendText || sublabel ? (
        <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-border/60 pt-2.5">
          {trendText ? (
            <span
              className={cn(
                'inline-flex items-center gap-1 text-[12px] leading-[1.4]',
                TREND_CLASSES[trendDirection],
              )}
            >
              <TrendIcon className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
              <span>{trendText}</span>
            </span>
          ) : (
            <span />
          )}
          {sublabel ? (
            <span className="text-[12px] text-text-muted">{sublabel}</span>
          ) : null}
        </div>
      ) : null}
    </div>
  );
}
