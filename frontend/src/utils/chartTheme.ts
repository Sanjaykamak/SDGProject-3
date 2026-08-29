export const chartTheme = {
  grid: "#E2E8F0",
  axis: "#64748B",
  tick: { fontSize: 11, fill: "#64748B" },
  tooltip: {
    background: "#FFFFFF",
    border: "1px solid #BBF7D0",
    color: "#14532D",
    borderRadius: 8,
    fontSize: 12,
  },
  series: ["#16A34A", "#0EA5E9", "#F59E0B", "#F43F5E", "#8B5CF6", "#14B8A6"],
  primary: "#16A34A",
  secondary: "#0EA5E9",
  yield: "#D97706",
  risk: "#E11D48",
  moisture: "#0D9488",
  muted: "#94A3B8",
};

export const markerColor = (risk: string): string => {
  if (risk === "CRITICAL") return "#E11D48";
  if (risk === "HIGH") return "#EA580C";
  if (risk === "MODERATE") return "#D97706";
  return "#16A34A";
};
