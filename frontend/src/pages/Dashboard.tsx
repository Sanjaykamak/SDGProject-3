import type { ReactNode } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api, type DashboardResponse } from "../services/api";
import { formatNumber } from "../utils/format";
import { chartTheme } from "../utils/chartTheme";
import { EmptyState, ErrorState, LoadingState, PageHeader, RiskBadge } from "../components/ui";
import { useRefreshable } from "../hooks/useRefreshable";

export default function Dashboard() {
  const { data, error, loading } = useRefreshable<DashboardResponse>(() => api.dashboard());

  if (loading) return <LoadingState />;
  if (error) return <ErrorState message={error} />;
  if (!data) return <EmptyState message="No dashboard data yet." />;

  const k = data.kpis;
  const cards = [
    { label: "Farms monitored", value: k.total_farms, accent: "from-emerald-500 to-emerald-400", valueClass: "text-emerald-700" },
    { label: "Cultivated area (ha)", value: formatNumber(k.total_area_ha), accent: "from-lime-500 to-emerald-400", valueClass: "text-lime-700" },
    { label: "Avg crop health", value: formatNumber(k.average_crop_health, 0), accent: "from-teal-500 to-emerald-400", valueClass: "text-teal-700" },
    { label: "High disease-risk farms", value: k.high_disease_risk_farms, accent: "from-rose-500 to-orange-400", valueClass: "text-rose-700" },
    { label: "Total predicted yield (t)", value: formatNumber(k.total_predicted_yield_t), accent: "from-amber-500 to-yellow-400", valueClass: "text-amber-700" },
    { label: "Avg irrigation (mm)", value: formatNumber(k.average_irrigation_mm), accent: "from-sky-500 to-cyan-400", valueClass: "text-sky-700" },
    { label: "Water usage (L)", value: formatNumber(k.water_usage_litres, 0), accent: "from-cyan-500 to-sky-400", valueClass: "text-cyan-700" },
    { label: "Active alerts", value: k.active_alerts, accent: "from-orange-500 to-rose-400", valueClass: "text-orange-700" },
  ];

  return (
    <div>
      <PageHeader
        title="Agricultural operations dashboard"
        subtitle="Live estimates from the AI CropGuard demonstration farms in Telangana. Dataset: SYNTHETIC DEMONSTRATION DATA."
      />
      <div className="mb-4 inline-flex rounded-full bg-amber-50 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.12em] text-amber-700 ring-1 ring-amber-200">
        {data.dataset_label}
      </div>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {cards.map((c) => (
          <div key={c.label} className="panel-pad overflow-hidden">
            <div className={`mb-3 h-1 w-12 rounded-full bg-gradient-to-r ${c.accent}`} />
            <div className="kpi-label">{c.label}</div>
            <div className={`mt-2 text-2xl font-semibold tracking-tight ${c.valueClass}`}>{c.value}</div>
          </div>
        ))}
      </div>

      <div className="mt-6 grid gap-4 lg:grid-cols-2">
        <ChartCard title="Crop health distribution">
          <PieChartPanel data={data.charts.crop_health_distribution} />
        </ChartCard>
        <ChartCard title="Disease-risk distribution">
          <PieChartPanel data={data.charts.disease_risk_distribution} />
        </ChartCard>
        <ChartCard title="Crop-wise predicted yield">
          <BarPanel data={data.charts.crop_wise_yield} x="crop" y="yield_t_ha" color={chartTheme.yield} />
        </ChartCard>
        <ChartCard title="Area-wise crop health">
          <BarPanel data={data.charts.area_wise_crop_health} x="location" y="health" color={chartTheme.primary} />
        </ChartCard>
        <ChartCard title="Rainfall trend (mm)">
          <LinePanel data={data.charts.rainfall_trend} color={chartTheme.secondary} />
        </ChartCard>
        <ChartCard title="Soil moisture trend (%)">
          <LinePanel data={data.charts.soil_moisture_trend} color={chartTheme.moisture} />
        </ChartCard>
        <ChartCard title="Irrigation requirement trend (mm)">
          <LinePanel data={data.charts.irrigation_trend} color={chartTheme.secondary} />
        </ChartCard>
        <ChartCard title="Previous vs predicted yield">
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={data.charts.actual_vs_predicted_yield}>
              <CartesianGrid strokeDasharray="3 3" stroke={chartTheme.grid} />
              <XAxis dataKey="farm" hide />
              <YAxis stroke={chartTheme.axis} tick={chartTheme.tick} />
              <Tooltip contentStyle={chartTheme.tooltip} />
              <Legend />
              <Bar dataKey="previous" fill={chartTheme.muted} name="Previous yield" radius={[4, 4, 0, 0]} />
              <Bar dataKey="predicted" fill={chartTheme.yield} name="Predicted yield" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>

      <div className="mt-6 grid gap-4 lg:grid-cols-3">
        <div className="panel-pad lg:col-span-2">
          <h2 className="mb-4 text-base font-semibold text-slate-900">Farm status</h2>
          <div className="overflow-x-auto">
            <table>
              <thead>
                <tr>
                  <th>Farm</th>
                  <th>Location</th>
                  <th>Crop</th>
                  <th>Health</th>
                  <th>Disease risk</th>
                  <th>Irrigation</th>
                  <th>Expected yield</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {data.farms.map((row) => (
                  <tr key={String(row.farm_id)}>
                    <td>{row.farm}</td>
                    <td>{row.location}</td>
                    <td>{row.crop}</td>
                    <td>
                      <RiskBadge value={String(row.health)} />
                    </td>
                    <td>
                      <RiskBadge value={String(row.disease_risk)} />
                    </td>
                    <td>
                      <RiskBadge value={String(row.irrigation)} />
                    </td>
                    <td>{formatNumber(Number(row.expected_yield), 2)} t/ha</td>
                    <td>
                      <RiskBadge value={String(row.status)} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
        <div className="space-y-4">
          <div className="panel-pad">
            <h2 className="mb-3 text-base font-semibold text-slate-900">Insights</h2>
            <ul className="space-y-2 text-sm text-slate-700">
              {data.insights.map((item) => (
                <li key={item} className="rounded-lg border border-emerald-100 bg-emerald-50/70 p-3">
                  {item}
                </li>
              ))}
            </ul>
          </div>
          <div className="panel-pad">
            <h2 className="mb-3 text-base font-semibold text-slate-900">Areas requiring attention</h2>
            {data.attention.length === 0 ? (
              <p className="text-sm text-slate-500">No farms currently flagged for urgent attention.</p>
            ) : (
              <ul className="space-y-2 text-sm">
                {data.attention.map((a) => (
                  <li key={a.farm} className="rounded-lg border border-rose-200 bg-rose-50 p-3">
                    <div className="font-medium text-rose-900">{a.farm}</div>
                    <div className="text-rose-700/80">
                      {a.location} · {a.reason}
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

function ChartCard({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="panel-pad">
      <h2 className="mb-3 text-base font-semibold text-slate-900">{title}</h2>
      {children}
    </div>
  );
}

function PieChartPanel({ data }: { data: Array<Record<string, string | number>> }) {
  return (
    <ResponsiveContainer width="100%" height={240}>
      <PieChart>
        <Pie data={data} dataKey="value" nameKey="name" outerRadius={80}>
          {data.map((_, i) => (
            <Cell key={i} fill={chartTheme.series[i % chartTheme.series.length]} />
          ))}
        </Pie>
        <Tooltip contentStyle={chartTheme.tooltip} />
        <Legend />
      </PieChart>
    </ResponsiveContainer>
  );
}

function BarPanel({
  data,
  x,
  y,
  color,
}: {
  data: Array<Record<string, string | number>>;
  x: string;
  y: string;
  color: string;
}) {
  return (
    <ResponsiveContainer width="100%" height={240}>
      <BarChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke={chartTheme.grid} />
        <XAxis dataKey={x} stroke={chartTheme.axis} tick={chartTheme.tick} />
        <YAxis stroke={chartTheme.axis} tick={chartTheme.tick} />
        <Tooltip contentStyle={chartTheme.tooltip} />
        <Bar dataKey={y} fill={color} radius={[4, 4, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}

function LinePanel({ data, color }: { data: Array<Record<string, string | number>>; color: string }) {
  return (
    <ResponsiveContainer width="100%" height={240}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke={chartTheme.grid} />
        <XAxis dataKey="date" stroke={chartTheme.axis} tick={{ ...chartTheme.tick, fontSize: 10 }} />
        <YAxis stroke={chartTheme.axis} tick={chartTheme.tick} />
        <Tooltip contentStyle={chartTheme.tooltip} />
        <Line type="monotone" dataKey="value" stroke={color} dot={false} strokeWidth={2.25} activeDot={{ r: 4 }} />
      </LineChart>
    </ResponsiveContainer>
  );
}
