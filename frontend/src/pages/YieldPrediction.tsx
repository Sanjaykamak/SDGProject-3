import { useState } from "react";
import { api, type YieldResult } from "../services/api";
import { CROPS, formatNumber } from "../utils/format";
import { FactorList, PageHeader, RiskBadge } from "../components/ui";

const initial = {
  crop: "Maize",
  farm_area: 2,
  crop_age_days: 70,
  temperature: 29,
  rainfall: 5,
  soil_moisture: 40,
  soil_ph: 6.5,
  soil_nitrogen: 52,
  soil_phosphorus: 28,
  soil_potassium: 36,
  irrigation: 12,
  disease_risk: "MODERATE",
  previous_yield: 5.1,
};

export default function YieldPrediction() {
  const [form, setForm] = useState(initial);
  const [result, setResult] = useState<YieldResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      setResult(await api.predictYield(form));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Prediction failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div>
      <PageHeader
        title="Yield prediction"
        subtitle="Predicted tonnes per hectare from the demonstration yield model. The displayed range uses test-set residual spread, not a statistical confidence interval."
      />
      <div className="grid gap-6 lg:grid-cols-2">
        <form className="panel-pad grid gap-3" onSubmit={onSubmit}>
          <select value={form.crop} onChange={(e) => setForm({ ...form, crop: e.target.value })}>
            {CROPS.map((c) => (
              <option key={c}>{c}</option>
            ))}
          </select>
          <Num label="Farm area (ha)" value={form.farm_area} on={(v) => setForm({ ...form, farm_area: v })} step={0.1} />
          <Num label="Crop age (days)" value={form.crop_age_days} on={(v) => setForm({ ...form, crop_age_days: v })} />
          <Num label="Temperature (°C)" value={form.temperature} on={(v) => setForm({ ...form, temperature: v })} />
          <Num label="Rainfall (mm)" value={form.rainfall} on={(v) => setForm({ ...form, rainfall: v })} />
          <Num label="Soil moisture (%)" value={form.soil_moisture} on={(v) => setForm({ ...form, soil_moisture: v })} />
          <Num label="Soil pH" value={form.soil_ph} on={(v) => setForm({ ...form, soil_ph: v })} step={0.1} />
          <Num label="Nitrogen" value={form.soil_nitrogen} on={(v) => setForm({ ...form, soil_nitrogen: v })} />
          <Num label="Phosphorus" value={form.soil_phosphorus} on={(v) => setForm({ ...form, soil_phosphorus: v })} />
          <Num label="Potassium" value={form.soil_potassium} on={(v) => setForm({ ...form, soil_potassium: v })} />
          <Num label="Irrigation (mm)" value={form.irrigation} on={(v) => setForm({ ...form, irrigation: v })} />
          <label className="text-sm">
            <span className="mb-1 block text-[11px] font-medium uppercase tracking-wider text-slate-500">Disease risk</span>
            <select value={form.disease_risk} onChange={(e) => setForm({ ...form, disease_risk: e.target.value })}>
              {["LOW", "MODERATE", "HIGH", "CRITICAL"].map((r) => (
                <option key={r}>{r}</option>
              ))}
            </select>
          </label>
          <Num label="Historical yield (t/ha)" value={form.previous_yield} on={(v) => setForm({ ...form, previous_yield: v })} step={0.1} />
          <button className="primary mt-2" disabled={busy}>
            {busy ? "Predicting…" : "Predict Yield"}
          </button>
        </form>
        <div className="panel-pad">
          {error && <p className="text-red-700">{error}</p>}
          {!result && !error && <p className="text-sm text-slate-500">Run a prediction to see expected yield and associated factors.</p>}
          {result && (
            <div className="space-y-4">
              <div className="flex items-end justify-between">
                <div>
                  <div className="kpi-label">Expected yield</div>
                  <div className="text-3xl font-semibold tracking-tight text-amber-600">{formatNumber(result.yield_t_ha, 2)} t/ha</div>
                  <div className="text-sm text-slate-500">
                    Range {formatNumber(result.yield_low, 2)}–{formatNumber(result.yield_high, 2)} t/ha
                  </div>
                </div>
                <RiskBadge value={result.yield_category} />
              </div>
              <div className="rounded-md border border-slate-200 bg-slate-50 p-3 text-sm">
                Expected production for {result.farm_area} ha:{" "}
                <strong>{formatNumber(result.total_production_t, 2)} tonnes</strong>
              </div>
              <p className="text-sm text-slate-700">{result.explanation}</p>
              <div className="rounded-md border border-slate-200 bg-slate-50 p-3 text-sm">{result.recommended_action}</div>
              <FactorList factors={result.factors} />
              <p className="note">{result.range_method}</p>
              <p className="note">{result.disclaimer}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function Num({
  label,
  value,
  on,
  step = 1,
}: {
  label: string;
  value: number;
  on: (v: number) => void;
  step?: number;
}) {
  return (
    <label className="text-sm">
      <span className="mb-1 block text-[11px] font-medium uppercase tracking-wider text-slate-500">{label}</span>
      <input type="number" step={step} value={value} onChange={(e) => on(Number(e.target.value))} />
    </label>
  );
}
