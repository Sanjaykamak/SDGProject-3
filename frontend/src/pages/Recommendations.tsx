import { api, type ListResponse, type Recommendation } from "../services/api";
import { EmptyState, ErrorState, LoadingState, PageHeader, RiskBadge } from "../components/ui";
import { useRefreshable } from "../hooks/useRefreshable";

export default function Recommendations() {
  const { data, error, loading } = useRefreshable<ListResponse<Recommendation>>(() => api.recommendations());

  if (loading) return <LoadingState />;
  if (error) return <ErrorState message={error} />;
  if (!data || data.items.length === 0) return <EmptyState message="No recommendations for the current scenario." />;

  return (
    <div>
      <PageHeader
        title="Actionable recommendations"
        subtitle="Generated from current model outputs for each demonstration farm. These are decision-support suggestions, not agronomic prescriptions."
      />
      <div className="grid gap-4">
        {data.items.map((item) => (
          <article key={item.id} className="panel-pad">
            <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-base font-semibold text-slate-900">{item.title}</h2>
              <RiskBadge value={item.category} />
            </div>
            <p className="text-sm text-slate-700">{item.message}</p>
            <div className="mt-3 text-xs text-slate-500">
              {item.farm_name} · {item.location} · priority {item.priority}
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
