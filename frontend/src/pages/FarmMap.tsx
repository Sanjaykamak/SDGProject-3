import { MapContainer, Marker, Popup, TileLayer } from "react-leaflet";
import L from "leaflet";
import { api, type MapResponse } from "../services/api";
import { formatNumber } from "../utils/format";
import { markerColor } from "../utils/chartTheme";
import { ErrorState, LoadingState, PageHeader, RiskBadge } from "../components/ui";
import { useRefreshable } from "../hooks/useRefreshable";

function markerIcon(risk: string) {
  const color = markerColor(risk);
  return L.divIcon({
    className: "",
    html: `<div style="width:16px;height:16px;border-radius:999px;background:${color};border:2px solid #ffffff;box-shadow:0 0 0 3px ${color}33"></div>`,
    iconSize: [16, 16],
    iconAnchor: [8, 8],
  });
}

export default function FarmMap() {
  const { data, error, loading } = useRefreshable<MapResponse>(() => api.map());

  if (loading) return <LoadingState />;
  if (error) return <ErrorState message={error} />;
  if (!data) return null;

  return (
    <div>
      <PageHeader
        title="Farm map"
        subtitle="Demonstration farms across Telangana. Marker colour follows estimated disease-risk category. Locations are illustrative, not surveyed field coordinates."
      />
      <div className="panel overflow-hidden">
        <div className="h-[620px]">
          <MapContainer center={[data.center.lat, data.center.lon]} zoom={7} style={{ height: "100%", width: "100%" }}>
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            {data.farms.map((farm) => (
              <Marker
                key={farm.farm_id}
                position={[farm.latitude, farm.longitude]}
                icon={markerIcon(farm.disease_risk)}
              >
                <Popup>
                  <div className="min-w-56 space-y-1 text-sm text-slate-900">
                    <div className="font-semibold">{farm.name}</div>
                    <div>
                      {farm.location} · {farm.crop} · {farm.area} ha
                    </div>
                    <div>Health: {farm.health_status}</div>
                    <div>
                      Disease risk: {farm.disease_risk} ({Math.round(farm.disease_probability * 100)}%)
                    </div>
                    <div>Soil moisture: {formatNumber(farm.soil_moisture, 0)}%</div>
                    <div>
                      Irrigation: {farm.irrigation_level} ({formatNumber(farm.irrigation_mm)} mm)
                    </div>
                    <div>Expected yield: {formatNumber(farm.expected_yield, 2)} t/ha</div>
                    <div>Status: {farm.status}</div>
                  </div>
                </Popup>
              </Marker>
            ))}
          </MapContainer>
        </div>
      </div>
      <div className="mt-4 flex flex-wrap gap-3 text-xs text-slate-600">
        {["LOW", "MODERATE", "HIGH", "CRITICAL"].map((r) => (
          <RiskBadge key={r} value={r} />
        ))}
      </div>
    </div>
  );
}
