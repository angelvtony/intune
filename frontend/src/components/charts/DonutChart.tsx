import { Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts';
import { CHART_COLORS } from '@/components/charts/chartPalette';
import { ChartTooltip } from '@/components/charts/ChartTooltip';

export interface DonutSlice {
  name: string;
  value: number;
  color: string;
}

export interface DonutChartProps {
  data: readonly DonutSlice[];
  centerValue: string | number;
  centerLabel: string;
  valueSuffix?: string;
}

export function DonutChart({
  data,
  centerValue,
  centerLabel,
  valueSuffix = '',
}: DonutChartProps) {
  const mutableData = data
    .filter((item) => item.value > 0)
    .map((item) => ({ ...item }));

  return (
    <div className="relative h-full w-full">
      <div className="pointer-events-none absolute inset-0 bottom-7 flex flex-col items-center justify-center">
        <span className="font-mono text-[22px] font-bold leading-none text-text-primary">
          {centerValue}
        </span>
        <span className="mt-1 text-[11px] uppercase tracking-[0.4px] text-text-muted">
          {centerLabel}
        </span>
      </div>

      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={mutableData}
            dataKey="value"
            nameKey="name"
            cx="50%"
            cy="46%"
            innerRadius={56}
            outerRadius={80}
            paddingAngle={2}
            stroke={CHART_COLORS.surface}
            strokeWidth={2}
            isAnimationActive={false}
          >
            {mutableData.map((entry) => (
              <Cell key={entry.name} fill={entry.color} />
            ))}
          </Pie>
          <Tooltip content={<ChartTooltip valueSuffix={valueSuffix} />} />
          <Legend
            wrapperStyle={{ fontSize: 12, color: CHART_COLORS.muted }}
            iconType="circle"
            iconSize={8}
          />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
