import { useState } from "react";
import { api, type IrrigationResult } from "../services/api";
import { CROPS, formatNumber } from "../utils/format";
import { FactorList, PageHeader, RiskBadge } from "../components/ui";

const initial = {
  crop: "Rice",
  crop_age_days: 55,
  farm_area: 2,
  temperature: 34,
  humidity: 48,
  rainfall: 2,
  soil_moisture: 31,
  soil_type: "Clay Loam",
  irrigation_amount: 24,
  expected_rainfall: 4,
  wind_speed: 3.2,
};

export default function IrrigationAdvisor() {
  const [form, setForm] = useState(initial);
  const [result, setResult] = useState<IrrigationResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      setResult(await api.predictIrrigation(form));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Prediction failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div>
      <PageHeader
        title="Irrigation advisor"
        subtitle="Model-based millimetre estimate of irrigation requirement. This does not replace professional agronomic advice or in-field soil checks."
      />
      <div className="grid gap-6 lg:grid-cols-2">
        <form className="panel-pad grid gap-3" onSubmit={onSubmit}>
          <label className="text-[11px] font-medium uppercase tracking-wider text-slate-500">Crop</label>
          <select value={form.crop} onChange={(e) => setForm({ ...form, crop: e.target.value })}>
            {CROPS.map((c) => (
              <option key={c}>{c}</option>
            ))}
          </select>
          <Num label="Crop age (days)" value={form.crop_age_days} on={(v) => setForm({ ...form, crop_age_days: v })} />
          <Num label="Farm area (ha)" value={form.farm_area} on={(v) => setForm({ ...form, farm_area: v })} step={0.1} />
          <Num label="Temperature (°C)" value={form.temperature} on={(v) => setForm({ ...form, temperature: v })} />
          <Num label="Humidity (%)" value={form.humidity} on={(v) => setForm({ ...form, humidity: v })} />
          <Num label="Rainfall (mm)" value={form.rainfall} on={(v) => setForm({ ...form, rainfall: v })} />
          <Num label="Soil moisture (%)" value={form.soil_moisture} on={(v) => setForm({ ...form, soil_moisture: v })} />
          <label className="text-sm">
            <span className="mb-1 block text-[11px] font-medium uppercase tracking-wider text-slate-500">Soil type</span>
            <input value={form.soil_type} onChange={(e) => setForm({ ...form, soil_type: e.target.value })} />
          </label>
          <Num label="Recent irrigation (mm)" value={form.irrigation_amount} on={(v) => setForm({ ...form, irrigation_amount: v })} />
          <Num label="Expected rainfall (mm)" value={form.expected_rainfall} on={(v) => setForm({ ...form, expected_rainfall: v })} />
          <button className="primary mt-2" disabled={busy}>
            {busy ? "Calculating…" : "Calculate Irrigation Requirement"}
          </button>
        </form>
        <div className="panel-pad">
          {error && <p className="text-red-700">{error}</p>}
          {!result && !error && (
            <p className="text-sm text-slate-500">Enter farm conditions to estimate irrigation requirement and potential water savings.</p>
          )}
          {result && (
            <div className="space-y-4">
              <div className="flex items-end justify-between">
                <div>
                  <div className="kpi-label">Recommended irrigation</div>
                  <div className="text-3xl font-semibold tracking-tight text-sky-600">{formatNumber(result.irrigation_mm)} mm</div>
                </div>
                <RiskBadge value={result.irrigation_level} />
              </div>
              <div className="grid grid-cols-2 gap-3 text-sm">
                <Stat label="Estimated water" value={`${formatNumber(result.water_litres, 0)} L`} />
                <Stat label="Farm area" value={`${result.farm_area} ha`} />
                <Stat label="Current irrigation" value={`${formatNumber(result.current_irrigation_mm)} mm`} />
                <Stat
                  label="Estimated potential water saving"
                  value={`${formatNumber(result.potential_saving_mm)} mm / ${formatNumber(result.potential_saving_litres, 0)} L`}
                />
              </div>
              <p className="text-sm text-slate-700">{result.explanation}</p>
              <div className="rounded-md border border-slate-200 bg-slate-50 p-3 text-sm text-slate-700">{result.water_saving_note}</div>
              <FactorList factors={result.factors} />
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

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md border border-slate-200 bg-slate-50 p-3">
      <div className="text-[11px] font-medium uppercase tracking-wider text-slate-500">{label}</div>
      <div className="mt-1 font-medium">{value}</div>
    </div>
  );
}
