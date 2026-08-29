import { useMemo, useState } from "react";
import { api, type CropHealthResponse } from "../services/api";
import { CROPS, formatNumber } from "../utils/format";
import { EmptyState, ErrorState, LoadingState, PageHeader, RiskBadge } from "../components/ui";
import { useRefreshable } from "../hooks/useRefreshable";

export default function CropHealth() {
  const [crop, setCrop] = useState("");
  const [location, setLocation] = useState("");
  const [risk, setRisk] = useState("");
  const params = useMemo(() => {
    const p: Record<string, string> = {};
    if (crop) p.crop = crop;
    if (location) p.location = location;
    if (risk) p.risk = risk;
    return p;
  }, [crop, location, risk]);
  const { data, error, loading } = useRefreshable<CropHealthResponse>(() => api.cropHealth(params), [params]);

  return (
    <div>
      <PageHeader
        title="Crop health"
        subtitle="Current estimated health of demonstration farms. Filter by crop, location or disease-risk category."
      />
      <div className="mb-5 grid gap-3 md:grid-cols-3">
        <select value={crop} onChange={(e) => setCrop(e.target.value)}>
          <option value="">All crops</option>
          {CROPS.map((c) => (
            <option key={c}>{c}</option>
          ))}
        </select>
        <input placeholder="Filter location" value={location} onChange={(e) => setLocation(e.target.value)} />
        <select value={risk} onChange={(e) => setRisk(e.target.value)}>
          <option value="">All risk levels</option>
          {["LOW", "MODERATE", "HIGH", "CRITICAL"].map((r) => (
            <option key={r}>{r}</option>
          ))}
        </select>
      </div>
      {loading && <LoadingState />}
      {error && <ErrorState message={error} />}
      {data && data.items.length === 0 && <EmptyState message="No farms match these filters." />}
      {data && data.items.length > 0 && (
        <div className="panel-pad overflow-x-auto">
          <table>
            <thead>
              <tr>
                <th>Crop</th>
                <th>Location</th>
                <th>Age (days)</th>
                <th>Disease risk</th>
                <th>Soil moisture</th>
                <th>Temp</th>
                <th>Humidity</th>
                <th>Expected yield</th>
                <th>Health</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((row) => (
                <tr key={String(row.farm_id)}>
                  <td>{row.crop}</td>
                  <td>{row.location}</td>
                  <td>{row.age}</td>
                  <td>
                    <RiskBadge value={String(row.disease_risk)} />
                  </td>
                  <td>{formatNumber(Number(row.soil_moisture), 0)}%</td>
                  <td>{formatNumber(Number(row.temperature), 1)}°C</td>
                  <td>{formatNumber(Number(row.humidity), 0)}%</td>
                  <td>{formatNumber(Number(row.expected_yield), 2)} t/ha</td>
                  <td>
                    <RiskBadge value={String(row.health_status)} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
