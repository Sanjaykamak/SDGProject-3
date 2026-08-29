import { impactClass, riskClass } from "../utils/format";

export function RiskBadge({ value }: { value: string }) {
  return <span className={riskClass(value)}>{value}</span>;
}

export function PageHeader({
  title,
  subtitle,
}: {
  title: string;
  subtitle: string;
}) {
  return (
    <div className="mb-6">
      <h1 className="text-2xl font-semibold tracking-tight text-slate-900">{title}</h1>
      <p className="mt-1 max-w-3xl text-sm text-slate-500">{subtitle}</p>
    </div>
  );
}

export function LoadingState({ label = "Loading agricultural data…" }: { label?: string }) {
  return (
    <div className="panel-pad flex items-center gap-3 text-sm text-emerald-800">
      <span className="h-2 w-2 animate-pulse rounded-full bg-emerald-500" />
      {label}
    </div>
  );
}

export function ErrorState({ message }: { message: string }) {
  return (
    <div className="rounded-xl border border-rose-200 bg-rose-50 p-5 text-sm text-rose-800">
      {message}
    </div>
  );
}

export function EmptyState({ message }: { message: string }) {
  return <div className="panel-pad text-sm text-slate-500">{message}</div>;
}

export function FactorList({
  factors,
}: {
  factors: { factor: string; value: number; impact: string; note: string }[];
}) {
  return (
    <div className="divide-y divide-slate-100 overflow-hidden rounded-xl border border-slate-200">
      {factors.map((f) => (
        <div
          key={f.factor}
          className="flex items-center justify-between px-3 py-2.5 transition hover:bg-emerald-50/70"
        >
          <div>
            <div className="text-sm font-medium text-slate-800">{f.factor}</div>
            <div className="text-xs text-slate-500">{f.note}</div>
          </div>
          <div className="text-right">
            <div className="text-sm text-slate-800">{f.value}</div>
            <div className={`text-[11px] font-semibold uppercase tracking-wide ${impactClass(f.impact)}`}>
              {f.impact}
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
