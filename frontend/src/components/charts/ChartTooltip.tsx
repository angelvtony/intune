export interface TooltipEntry {
  name?: string | number;
  value?: string | number | ReadonlyArray<string | number>;
  color?: string;
  dataKey?: string | number;
}

export interface ChartTooltipProps {
  active?: boolean;
  payload?: readonly TooltipEntry[];
  label?: string | number;
  valueSuffix?: string;
}

export function ChartTooltip({
  active,
  payload,
  label,
  valueSuffix = '',
}: ChartTooltipProps) {
  if (!active || !payload || payload.length === 0) {
    return null;
  }

  return (
    <div className="rounded-md border border-border bg-raised-surface px-3 py-2.5">
      {label !== undefined && label !== '' ? (
        <p className="mb-1.5 text-[12px] font-medium text-text-muted">
          {String(label)}
        </p>
      ) : null}
      <div className="space-y-1">
        {payload.map((entry, idx) => {
          const val = Array.isArray(entry.value)
            ? entry.value.join(', ')
            : String(entry.value ?? '');
          return (
            <div
              key={`${String(entry.dataKey ?? idx)}-${idx}`}
              className="flex items-center justify-between gap-4 text-[13px]"
            >
              <span className="flex items-center gap-2 text-text-muted">
                <span
                  className="h-2 w-2 shrink-0 rounded-full"
                  style={{ backgroundColor: entry.color ?? '#83AE91' }}
                />
                <span>{String(entry.name ?? entry.dataKey ?? '')}</span>
              </span>
              <span className="font-mono font-medium text-text-primary">
                {val}
                {valueSuffix}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
