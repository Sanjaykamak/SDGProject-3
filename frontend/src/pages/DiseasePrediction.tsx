import { useState } from "react";
import { api, type DiseaseResult } from "../services/api";
import { CROPS } from "../utils/format";
import { FactorList, PageHeader, RiskBadge } from "../components/ui";

const initial = {
  crop: "Tomato",
  crop_age_days: 48,
  temperature: 31,
  humidity: 82,
  rainfall: 6,
  soil_moisture: 28,
  soil_ph: 6.4,
  soil_nitrogen: 48,
  soil_phosphorus: 26,
  soil_potassium: 38,
  pest_pressure: 42,
};

export default function DiseasePrediction() {
  const [form, setForm] = useState(initial);
  const [result, setResult] = useState<DiseaseResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  function set<K extends keyof typeof form>(key: K, value: (typeof form)[K]) {
    setForm((prev) => ({ ...prev, [key]: value }));
  }

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      setResult(await api.predictDisease(form));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Prediction failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div>
      <PageHeader
        title="Crop disease-risk prediction"
        subtitle="This estimates disease RISK from crop and environmental conditions. It does not identify a biological disease or replace field inspection."
      />
      <div className="grid gap-6 lg:grid-cols-2">
        <form className="panel-pad grid gap-3" onSubmit={onSubmit}>
          <label className="text-[11px] font-medium uppercase tracking-wider text-slate-500">Crop</label>
          <select value={form.crop} onChange={(e) => set("crop", e.target.value)}>
            {CROPS.map((c) => (
              <option key={c}>{c}</option>
            ))}
          </select>
          <Num label="Crop age (days)" value={form.crop_age_days} onChange={(v) => set("crop_age_days", v)} />
          <Num label="Temperature (°C)" value={form.temperature} onChange={(v) => set("temperature", v)} />
          <Num label="Humidity (%)" value={form.humidity} onChange={(v) => set("humidity", v)} />
          <Num label="Rainfall (mm)" value={form.rainfall} onChange={(v) => set("rainfall", v)} />
          <Num label="Soil moisture (%)" value={form.soil_moisture} onChange={(v) => set("soil_moisture", v)} />
          <Num label="Soil pH" value={form.soil_ph} onChange={(v) => set("soil_ph", v)} step={0.1} />
          <Num label="Nitrogen" value={form.soil_nitrogen} onChange={(v) => set("soil_nitrogen", v)} />
          <Num label="Phosphorus" value={form.soil_phosphorus} onChange={(v) => set("soil_phosphorus", v)} />
          <Num label="Potassium" value={form.soil_potassium} onChange={(v) => set("soil_potassium", v)} />
          <Num label="Pest pressure" value={form.pest_pressure} onChange={(v) => set("pest_pressure", v)} />
          <button className="primary mt-2" disabled={busy}>
            {busy ? "Analyzing…" : "Analyze Crop Health"}
          </button>
        </form>
        <div className="panel-pad">
          {error && <p className="text-red-700">{error}</p>}
          {!result && !error && (
            <p className="text-sm text-slate-500">
              Submit conditions to estimate crop disease risk probability and the associated factors.
            </p>
          )}
          {result && (
            <div className="space-y-4">
              <div className="flex items-end justify-between">
                <div>
                  <div className="kpi-label">Estimated disease probability</div>
                  <div className="text-3xl font-semibold tracking-tight text-rose-600">{Math.round(result.probability * 100)}%</div>
                </div>
                <RiskBadge value={result.risk_level} />
              </div>
              <p className="text-sm text-slate-700">{result.explanation}</p>
              <FactorList factors={result.factors} />
              <div className="rounded-md border border-slate-200 bg-slate-50 p-3 text-sm">{result.recommended_action}</div>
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
  onChange,
  step = 1,
}: {
  label: string;
  value: number;
  onChange: (v: number) => void;
  step?: number;
}) {
  return (
    <label className="text-sm">
      <span className="mb-1 block text-[11px] font-medium uppercase tracking-wider text-slate-500">{label}</span>
      <input type="number" step={step} value={value} onChange={(e) => onChange(Number(e.target.value))} />
    </label>
  );
}
