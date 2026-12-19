export const CHART_COLORS = {
  forest: '#83AE91',
  forestDark: '#5B8A6A',
  blue: '#83AFC4',
  blueDark: '#6A9FB0',
  amber: '#D9A653',
  rust: '#CE765D',
  muted: '#9AA9A8',
  border: '#35444A',
  surface: '#1C2931',
  raisedSurface: '#25343C',
  textPrimary: '#E8EDE8',
} as const;

export const CHART_SERIES_PALETTE = [
  CHART_COLORS.forest,
  CHART_COLORS.blue,
  CHART_COLORS.amber,
  CHART_COLORS.rust,
  CHART_COLORS.muted,
  CHART_COLORS.forestDark,
  CHART_COLORS.blueDark,
] as const;
