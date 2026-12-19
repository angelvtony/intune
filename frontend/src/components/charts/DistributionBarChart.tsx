import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { CHART_COLORS } from '@/components/charts/chartPalette';
import { ChartTooltip } from '@/components/charts/ChartTooltip';

export interface BarSeriesConfig {
  dataKey: string;
  label: string;
  color: string;
  stackId?: string;
}

export interface DistributionBarChartProps {
  data: readonly Record<string, string | number>[];
  xKey: string;
  series: readonly BarSeriesConfig[];
  layout?: 'vertical' | 'horizontal';
  yAxisUnit?: string;
  showLegend?: boolean;
}

export function DistributionBarChart({
  data,
  xKey,
  series,
  layout = 'horizontal',
  yAxisUnit = '',
  showLegend = true,
}: DistributionBarChartProps) {
  const mutableData = data.map((row) => ({ ...row }));
  const isVerticalLayout = layout === 'vertical';

  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart
        data={mutableData}
        layout={isVerticalLayout ? 'vertical' : 'horizontal'}
        margin={
          isVerticalLayout
            ? { top: 4, right: 16, left: 20, bottom: 4 }
            : { top: 8, right: 12, left: -12, bottom: 4 }
        }
      >
        <CartesianGrid
          stroke={CHART_COLORS.border}
          strokeOpacity={0.5}
          strokeDasharray="3 3"
          horizontal={!isVerticalLayout}
          vertical={isVerticalLayout}
        />
        {isVerticalLayout ? (
          <>
            <XAxis
              type="number"
              stroke={CHART_COLORS.border}
              tick={{ fill: CHART_COLORS.muted, fontSize: 12 }}
              tickLine={false}
              unit={yAxisUnit}
            />
            <YAxis
              type="category"
              dataKey={xKey}
              width={130}
              stroke={CHART_COLORS.border}
              tick={{ fill: CHART_COLORS.muted, fontSize: 12 }}
              tickLine={false}
            />
          </>
        ) : (
          <>
            <XAxis
              dataKey={xKey}
              stroke={CHART_COLORS.border}
              tick={{ fill: CHART_COLORS.muted, fontSize: 12 }}
              tickLine={false}
            />
            <YAxis
              stroke={CHART_COLORS.border}
              tick={{ fill: CHART_COLORS.muted, fontSize: 12 }}
              tickLine={false}
              unit={yAxisUnit}
              allowDecimals={false}
            />
          </>
        )}
        <Tooltip content={<ChartTooltip valueSuffix={yAxisUnit} />} />
        {showLegend ? (
          <Legend
            wrapperStyle={{ fontSize: 12, color: CHART_COLORS.muted, paddingTop: 8 }}
            iconType="circle"
            iconSize={8}
          />
        ) : null}
        {series.map((s) => (
          <Bar
            key={s.dataKey}
            dataKey={s.dataKey}
            name={s.label}
            fill={s.color}
            stackId={s.stackId}
            radius={s.stackId ? [0, 0, 0, 0] : [3, 3, 0, 0]}
            maxBarSize={36}
            isAnimationActive={false}
          />
        ))}
      </BarChart>
    </ResponsiveContainer>
  );
}
