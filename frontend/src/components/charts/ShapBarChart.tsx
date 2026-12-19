import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { CHART_COLORS } from '@/components/charts/chartPalette';
import { ChartTooltip } from '@/components/charts/ChartTooltip';

export interface ShapBarItem {
  feature: string;
  contribution: number;
  valueLabel?: string;
}

export interface ShapBarChartProps {
  data: readonly ShapBarItem[];
}

export function ShapBarChart({ data }: ShapBarChartProps) {
  const chartData = data.map((item) => ({
    label: item.valueLabel ? `${item.feature} (${item.valueLabel})` : item.feature,
    contribution: item.contribution,
  }));

  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart
        data={chartData}
        layout="vertical"
        margin={{ top: 4, right: 20, left: 40, bottom: 4 }}
      >
        <CartesianGrid
          stroke={CHART_COLORS.border}
          strokeOpacity={0.5}
          strokeDasharray="3 3"
          vertical
          horizontal={false}
        />
        <XAxis
          type="number"
          stroke={CHART_COLORS.border}
          tick={{ fill: CHART_COLORS.muted, fontSize: 11 }}
          tickLine={false}
        />
        <YAxis
          type="category"
          dataKey="label"
          width={185}
          stroke={CHART_COLORS.border}
          tick={{ fill: CHART_COLORS.textPrimary, fontSize: 11 }}
          tickLine={false}
        />
        <ReferenceLine x={0} stroke={CHART_COLORS.muted} strokeDasharray="3 3" />
        <Tooltip content={<ChartTooltip />} />
        <Bar dataKey="contribution" name="Illustrative Contribution" maxBarSize={22} isAnimationActive={false}>
          {chartData.map((entry) => (
            <Cell
              key={entry.label}
              fill={
                entry.contribution >= 0
                  ? CHART_COLORS.rust
                  : CHART_COLORS.forest
              }
            />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
