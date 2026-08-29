export const CROPS = [
  "Rice",
  "Wheat",
  "Maize",
  "Cotton",
  "Tomato",
  "Chilli",
  "Groundnut",
  "Sugarcane",
] as const;

export function riskClass(level: string): string {
  const value = level.toUpperCase();
  if (value === "CRITICAL" || value === "URGENT" || value === "POOR") {
    return "badge-critical";
  }
  if (value === "HIGH" || value === "STRESSED" || value === "ATTENTION") {
    return "badge-high";
  }
  if (value === "MODERATE" || value === "WATCH" || value === "FAIR") {
    return "badge-moderate";
  }
  return "badge-low";
}

export function formatNumber(value: number, digits = 1): string {
  return Number(value).toLocaleString(undefined, {
    maximumFractionDigits: digits,
    minimumFractionDigits: digits,
  });
}

export function impactClass(impact: string): string {
  if (impact.startsWith("HIGH")) return "text-rose-600";
  if (impact.startsWith("MEDIUM")) return "text-amber-600";
  return "text-emerald-600";
}
