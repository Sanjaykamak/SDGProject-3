import { useMemo, useState } from "react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api, type HistoryResponse } from "../services/api";
import { CROPS } from "../utils/format";
import { chartTheme } from "../utils/chartTheme";
import { ErrorState, LoadingState, PageHeader } from "../components/ui";
import { useRefreshable } from "../hooks/useRefreshable";

export default function History() {
  const [crop, setCrop] = useState("");
  const [location, setLocation] = useState("");
  const [start, setStart] = useState("");
  const [end, setEnd] = useState("");
  const params = useMemo(() => {
    const p: Record<string, string> = {};
    if (crop) p.crop = crop;
    if (location) p.location = location;
    if (start) p.start = start;
    if (end) p.end = end;
    return p;
  }, [crop, location, start, end]);
  const { data, error, loading } = useRefreshable<HistoryResponse>(() => api.history(params), [params]);

  return (
    <div>
      <PageHeader
        title="Historical analytics"
        subtitle="Trends from the synthetic demonstration dataset. Recent days can reflect the active demo scenario overlay."
      />
      <div className="mb-5 grid gap-3 md:grid-cols-4">
        <select value={crop} onChange={(e) => setCrop(e.target.value)}>
          <option value="">All crops</option>
          {CROPS.map((c) => (
            <option key={c}>{c}</option>
          ))}
        </select>
        <input placeholder="Area / location" value={location} onChange={(e) => setLocation(e.target.value)} />
        <input type="date" value={start} onChange={(e) => setStart(e.target.value)} />
        <input type="date" value={end} onChange={(e) => setEnd(e.target.value)} />
      </div>
      {loading && <LoadingState />}
      {error && <ErrorState message={error} />}
      {data && (
        <>
          <p className="note mb-4">{data.note}</p>
          <div className="grid gap-4 lg:grid-cols-2">
            <Trend title="Crop health trend" data={data.crop_health_trend} color={chartTheme.primary} />
            <Trend title="Disease-risk proxy (humidity)" data={data.disease_risk_trend} color={chartTheme.risk} />
            <Trend title="Water usage / irrigation (mm)" data={data.water_usage} color={chartTheme.secondary} />
            <Trend title="Yield trend" data={data.yield_trend} color={chartTheme.yield} />
            <Trend title="Rainfall (mm)" data={data.rainfall} color={chartTheme.secondary} />
            <Trend title="Soil moisture (%)" data={data.soil_moisture} color={chartTheme.moisture} />
          </div>
        </>
      )}
    </div>
  );
}

function Trend({
  title,
  data,
  color,
}: {
  title: string;
  data: { date: string; value: number }[];
  color: string;
}) {
  return (
    <div className="panel-pad">
      <h2 className="mb-3 text-base font-semibold text-slate-900">{title}</h2>
      <ResponsiveContainer width="100%" height={240}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke={chartTheme.grid} />
          <XAxis dataKey="date" stroke={chartTheme.axis} tick={{ ...chartTheme.tick, fontSize: 10 }} />
          <YAxis stroke={chartTheme.axis} tick={chartTheme.tick} />
          <Tooltip contentStyle={chartTheme.tooltip} />
          <Line type="monotone" dataKey="value" stroke={color} dot={false} strokeWidth={2.25} activeDot={{ r: 4 }} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
