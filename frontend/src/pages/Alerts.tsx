import { api, type AlertItem, type ListResponse } from "../services/api";
import { EmptyState, ErrorState, LoadingState, PageHeader, RiskBadge } from "../components/ui";
import { useRefreshable } from "../hooks/useRefreshable";

export default function Alerts() {
  const { data, error, loading, reload } = useRefreshable<ListResponse<AlertItem>>(() => api.alerts());

  async function ack(id: number) {
    await api.acknowledgeAlert(id);
    await reload();
  }

  if (loading) return <LoadingState />;
  if (error) return <ErrorState message={error} />;
  if (!data || data.items.length === 0) return <EmptyState message="No alerts for the current scenario." />;

  return (
    <div>
      <PageHeader
        title="Agricultural alerts"
        subtitle="Automatically generated when estimated disease risk, water stress, crop health or yield conditions warrant attention."
      />
      <div className="grid gap-4">
        {data.items.map((alert) => (
          <article key={alert.id} className="panel-pad">
            <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
              <div>
                <div className="text-[11px] font-medium uppercase tracking-wider text-slate-500">{alert.alert_type}</div>
                <h2 className="text-base font-semibold text-slate-900">{alert.title}</h2>
              </div>
              <RiskBadge value={alert.severity} />
            </div>
            <p className="text-sm text-slate-700">{alert.message}</p>
            {alert.factors && <p className="mt-2 text-xs text-slate-500">Primary factors: {alert.factors}</p>}
            <p className="mt-2 text-sm">Recommended action: {alert.recommended_action}</p>
            <div className="mt-4 flex items-center justify-between">
              <span className="text-xs text-slate-500">
                {alert.farm_name} · {alert.location}
              </span>
              {alert.acknowledged ? (
                <span className="text-xs text-slate-600">Acknowledged</span>
              ) : (
                <button className="ghost" onClick={() => void ack(alert.id)}>
                  Acknowledge
                </button>
              )}
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
