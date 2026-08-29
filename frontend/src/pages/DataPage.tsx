import { useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, type DataStats, type ModelsResponse } from "../services/api";
import { chartTheme } from "../utils/chartTheme";
import { ErrorState, LoadingState, PageHeader } from "../components/ui";
import { useRefreshable } from "../hooks/useRefreshable";

export default function DataPage() {
  const stats = useRefreshable<DataStats>(() => api.dataStats());
  const models = useRefreshable<ModelsResponse>(() => api.models());
  const [uploadMsg, setUploadMsg] = useState<string | null>(null);
  const [uploadErr, setUploadErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onUpload(file: File | undefined) {
    if (!file) return;
    setBusy(true);
    setUploadErr(null);
    setUploadMsg(null);
    try {
      const result = await api.uploadCsv(file);
      setUploadMsg(
        `${result.source_type}: accepted ${result.records} rows from ${result.filename}. ${result.note}`,
      );
      await stats.reload();
    } catch (err) {
      setUploadErr(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setBusy(false);
    }
  }

  if (stats.loading) return <LoadingState />;
  if (stats.error) return <ErrorState message={stats.error} />;
  const data = stats.data;
  if (!data) return null;

  const featureChart = Object.entries(data.statistics)
    .slice(0, 10)
    .map(([name, vals]) => ({ name, mean: vals.mean ?? 0 }));

  return (
    <div>
      <PageHeader
        title="Data management"
        subtitle="Inspect the synthetic demonstration dataset, review model evaluation metrics, and upload a CSV as USER DATA."
      />
      <div className="mb-4 inline-flex rounded border border-slate-200 bg-slate-50 px-3 py-1 text-[11px] font-medium uppercase tracking-wider text-slate-600">
        {data.source} · {data.label}
      </div>
      <div className="grid gap-4 md:grid-cols-4">
        <Stat label="Dataset" value={data.dataset_name} />
        <Stat label="Records" value={String(data.records)} />
        <Stat label="Columns" value={String(data.columns)} />
        <Stat label="Missing values" value={String(data.missing_values)} />
      </div>

      <div className="mt-6 grid gap-4 lg:grid-cols-2">
        <div className="panel-pad">
          <h2 className="mb-3 text-base font-semibold text-slate-900">Upload CSV (USER DATA)</h2>
          <p className="mb-3 text-sm text-slate-500">CSV only, maximum 5 MB. Invalid files are rejected without crashing.</p>
          <input
            type="file"
            accept=".csv,text/csv"
            disabled={busy}
            onChange={(e) => void onUpload(e.target.files?.[0])}
          />
          {uploadMsg && <p className="mt-3 text-sm text-slate-700">{uploadMsg}</p>}
          {uploadErr && <p className="mt-3 text-sm text-red-700">{uploadErr}</p>}
          <div className="mt-4 space-y-2 text-xs text-slate-500">
            {data.uploads.map((u) => (
              <div key={String(u.id)}>
                {String(u.source_type)} · {String(u.filename)} · {String(u.records)} rows · {String(u.status)}
              </div>
            ))}
          </div>
        </div>
        <div className="panel-pad">
          <h2 className="mb-3 text-base font-semibold text-slate-900">Feature means</h2>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={featureChart}>
              <CartesianGrid strokeDasharray="3 3" stroke={chartTheme.grid} />
              <XAxis dataKey="name" tick={{ ...chartTheme.tick, fontSize: 10 }} stroke={chartTheme.axis} />
              <YAxis stroke={chartTheme.axis} tick={chartTheme.tick} />
              <Tooltip contentStyle={chartTheme.tooltip} />
              <Bar dataKey="mean" fill={chartTheme.primary} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="mt-6 panel-pad">
        <h2 className="mb-3 text-base font-semibold text-slate-900">Feature list</h2>
        <div className="flex flex-wrap gap-2">
          {data.column_names.map((c) => (
            <span key={c} className="rounded border border-slate-200 bg-slate-50 px-3 py-1 text-xs text-slate-700">
              {c}
            </span>
          ))}
        </div>
      </div>

      <div className="mt-6 panel-pad overflow-x-auto">
        <h2 className="mb-3 text-base font-semibold text-slate-900">Data preview</h2>
        <table>
          <thead>
            <tr>
              {data.column_names.slice(0, 10).map((c) => (
                <th key={c}>{c}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.preview.slice(0, 8).map((row, i) => (
              <tr key={i}>
                {data.column_names.slice(0, 10).map((c) => (
                  <td key={c}>{String(row[c] ?? "")}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {models.data && (
        <div className="mt-6 panel-pad">
          <h2 className="mb-2 text-base font-semibold text-slate-900">Model information</h2>
          <p className="mb-2 text-sm text-slate-600">{models.data.evaluation_note}</p>
          <p className="mb-4 text-xs text-slate-500">{models.data.disclaimer}</p>
          <div className="grid gap-4 md:grid-cols-3">
            <MetricsCard title="Disease risk (classifier)" metrics={models.data.disease.metrics} keys={["accuracy", "precision_weighted", "recall_weighted", "f1_weighted", "roc_auc_weighted_ovr"]} />
            <MetricsCard title="Irrigation (regressor)" metrics={models.data.irrigation.metrics} keys={["mae", "rmse", "r2"]} />
            <MetricsCard title="Yield (regressor)" metrics={models.data.yield.metrics} keys={["mae", "rmse", "r2"]} />
          </div>
        </div>
      )}
      <p className="note mt-4">{data.disclaimer}</p>
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="panel-pad">
      <div className="kpi-label">{label}</div>
      <div className="mt-2 text-sm font-semibold text-slate-900">{value}</div>
    </div>
  );
}

function MetricsCard({
  title,
  metrics,
  keys,
}: {
  title: string;
  metrics: Record<string, unknown>;
  keys: string[];
}) {
  return (
    <div className="rounded-md border border-slate-200 bg-slate-50 p-4">
      <h3 className="mb-2 font-medium text-slate-900">{title}</h3>
      <ul className="space-y-1 text-sm">
        {keys.map((k) => (
          <li key={k} className="flex justify-between gap-3">
            <span className="text-slate-500">{k}</span>
            <span>{metrics[k] == null ? "—" : Number(metrics[k]).toFixed(3)}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
