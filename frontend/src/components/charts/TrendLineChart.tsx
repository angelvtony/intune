import {
  Area,
  AreaChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { CHART_COLORS } from '@/components/charts/chartPalette';
import { ChartTooltip } from '@/components/charts/ChartTooltip';

export interface TrendSeriesConfig {
  dataKey: string;
  label: string;
  color: string;
  dashed?: boolean;
}

export interface TrendLineChartProps {
  data: readonly Record<string, string | number>[];
  xKey: string;
  series: readonly TrendSeriesConfig[];
  variant?: 'line' | 'area';
  yAxisUnit?: string;
  yDomain?: [number | 'auto', number | 'auto'];
  referenceLine?: { y: number; label: string; color?: string };
}

export function TrendLineChart({
  data,
  xKey,
  series,
  variant = 'line',
  yAxisUnit = '',
  yDomain,
  referenceLine,
}: TrendLineChartProps) {
  const mutableData = data.map((row) => ({ ...row }));

  if (variant === 'area') {
    return (
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={mutableData} margin={{ top: 8, right: 12, left: -12, bottom: 4 }}>
          <CartesianGrid
            stroke={CHART_COLORS.border}
            strokeOpacity={0.5}
            strokeDasharray="3 3"
            vertical={false}
          />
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
            domain={yDomain}
          />
          <Tooltip content={<ChartTooltip valueSuffix={yAxisUnit} />} />
          <Legend
            wrapperStyle={{ fontSize: 12, color: CHART_COLORS.muted, paddingTop: 8 }}
            iconType="circle"
            iconSize={8}
          />
          {referenceLine ? (
            <ReferenceLine
              y={referenceLine.y}
              stroke={referenceLine.color ?? CHART_COLORS.amber}
              strokeDasharray="4 4"
              label={{
                value: referenceLine.label,
                fill: referenceLine.color ?? CHART_COLORS.amber,
                fontSize: 11,
                position: 'insideTopRight',
              }}
            />
          ) : null}
          {series.map((s) => (
            <Area
              key={s.dataKey}
              type="monotone"
              dataKey={s.dataKey}
              name={s.label}
              stroke={s.color}
              strokeWidth={2}
              fill={s.color}
              fillOpacity={0.14}
              isAnimationActive={false}
            />
          ))}
        </AreaChart>
      </ResponsiveContainer>
    );
  }

  return (
    <ResponsiveContainer width="100%" height="100%">
      <LineChart data={mutableData} margin={{ top: 8, right: 12, left: -12, bottom: 4 }}>
        <CartesianGrid
          stroke={CHART_COLORS.border}
          strokeOpacity={0.5}
          strokeDasharray="3 3"
          vertical={false}
        />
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
          domain={yDomain}
        />
        <Tooltip content={<ChartTooltip valueSuffix={yAxisUnit} />} />
        <Legend
          wrapperStyle={{ fontSize: 12, color: CHART_COLORS.muted, paddingTop: 8 }}
          iconType="circle"
          iconSize={8}
        />
        {referenceLine ? (
          <ReferenceLine
            y={referenceLine.y}
            stroke={referenceLine.color ?? CHART_COLORS.amber}
            strokeDasharray="4 4"
            label={{
              value: referenceLine.label,
              fill: referenceLine.color ?? CHART_COLORS.amber,
              fontSize: 11,
              position: 'insideTopRight',
            }}
          />
        ) : null}
        {series.map((s) => (
          <Line
            key={s.dataKey}
            type="monotone"
            dataKey={s.dataKey}
            name={s.label}
            stroke={s.color}
            strokeWidth={2}
            strokeDasharray={s.dashed ? '4 4' : undefined}
            dot={{ r: 3, fill: s.color, strokeWidth: 0 }}
            activeDot={{ r: 5 }}
            isAnimationActive={false}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}
