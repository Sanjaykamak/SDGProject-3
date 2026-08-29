export const API_BASE_URL =
  import.meta.env.VITE_API_URL?.replace(/\/$/, "") || "http://127.0.0.1:8002";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      ...(init?.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...(init?.headers || {}),
    },
  });
  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const data = await response.json();
      detail = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
    } catch {
      /* ignore */
    }
    throw new Error(detail);
  }
  return response.json() as Promise<T>;
}

export const api = {
  health: () => request("/api/health"),
  dashboard: () => request<DashboardResponse>("/api/dashboard"),
  farms: () => request<Farm[]>("/api/farms"),
  crops: () => request<Crop[]>("/api/crops"),
  cropHealth: (params?: Record<string, string>) => {
    const q = new URLSearchParams(params);
    const suffix = q.toString() ? `?${q}` : "";
    return request<CropHealthResponse>(`/api/crop-health${suffix}`);
  },
  map: () => request<MapResponse>("/api/map"),
  predictDisease: (body: Record<string, unknown>) =>
    request<DiseaseResult>("/api/predict-disease", { method: "POST", body: JSON.stringify(body) }),
  predictIrrigation: (body: Record<string, unknown>) =>
    request<IrrigationResult>("/api/predict-irrigation", { method: "POST", body: JSON.stringify(body) }),
  predictYield: (body: Record<string, unknown>) =>
    request<YieldResult>("/api/predict-yield", { method: "POST", body: JSON.stringify(body) }),
  diseaseHistory: () => request("/api/disease-history"),
  irrigationHistory: () => request("/api/irrigation-history"),
  yieldHistory: () => request("/api/yield-history"),
  history: (params?: Record<string, string>) => {
    const q = new URLSearchParams(params);
    const suffix = q.toString() ? `?${q}` : "";
    return request<HistoryResponse>(`/api/history${suffix}`);
  },
  recommendations: () => request<ListResponse<Recommendation>>("/api/recommendations"),
  alerts: () => request<ListResponse<AlertItem>>("/api/alerts"),
  createAlert: (body: Record<string, unknown>) =>
    request("/api/alerts", { method: "POST", body: JSON.stringify(body) }),
  acknowledgeAlert: (id: number) =>
    request(`/api/alerts/${id}/acknowledge`, { method: "POST" }),
  scenario: () => request<ScenarioResponse>("/api/scenario"),
  setScenario: (scenario: string) =>
    request<ScenarioResponse>("/api/scenario", { method: "POST", body: JSON.stringify({ scenario }) }),
  dataStats: () => request<DataStats>("/api/data/stats"),
  uploadCsv: async (file: File) => {
    const form = new FormData();
    form.append("file", file);
    const response = await fetch(`${API_BASE_URL}/api/data/upload`, { method: "POST", body: form });
    if (!response.ok) {
      let detail = `Upload failed (${response.status})`;
      try {
        const data = await response.json();
        detail = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
      } catch {
        /* ignore */
      }
      throw new Error(detail);
    }
    return response.json();
  },
  models: () => request<ModelsResponse>("/api/models"),
};

export interface Farm {
  id: number;
  name: string;
  location: string;
  district: string;
  state: string;
  country: string;
  latitude: number;
  longitude: number;
  crop_id: number;
  crop_name: string | null;
  farm_area_hectares: number;
  soil_type: string;
  bias_profile: string;
}

export interface Crop {
  id: number;
  name: string;
  typical_yield_min: number;
  typical_yield_max: number;
  water_need_mm: number;
  growing_days: number;
  opt_temp: number;
  opt_moisture: number;
  opt_ph: number;
}

export interface DashboardResponse {
  scenario: string;
  dataset_label: string;
  kpis: Record<string, number>;
  charts: Record<string, Array<Record<string, string | number>>>;
  farms: Array<Record<string, string | number>>;
  insights: string[];
  attention: Array<{ farm: string; location: string; status: string; reason: string }>;
}

export interface CropHealthResponse {
  scenario: string;
  count: number;
  items: Array<Record<string, string | number>>;
}

export interface MapResponse {
  scenario: string;
  center: { lat: number; lon: number };
  farms: Array<{
    farm_id: number;
    name: string;
    location: string;
    crop: string;
    area: number;
    latitude: number;
    longitude: number;
    health_status: string;
    health_score: number;
    disease_risk: string;
    disease_probability: number;
    irrigation_level: string;
    irrigation_mm: number;
    soil_moisture: number;
    expected_yield: number;
    status: string;
  }>;
}

export interface Factor {
  factor: string;
  value: number;
  impact: string;
  score: number;
  note: string;
}

export interface DiseaseResult {
  probability: number;
  risk_level: string;
  factors: Factor[];
  explanation: string;
  recommended_action: string;
  disclaimer: string;
}

export interface IrrigationResult {
  irrigation_mm: number;
  irrigation_level: string;
  water_litres: number;
  farm_area: number;
  current_irrigation_mm: number;
  potential_saving_mm: number;
  potential_saving_litres: number;
  factors: Factor[];
  explanation: string;
  water_saving_note: string;
  disclaimer: string;
}

export interface YieldResult {
  yield_t_ha: number;
  yield_low: number;
  yield_high: number;
  total_production_t: number;
  yield_category: string;
  farm_area: number;
  factors: Factor[];
  explanation: string;
  recommended_action: string;
  range_method: string;
  disclaimer: string;
}

export interface Recommendation {
  id: number;
  farm_id: number | null;
  farm_name: string | null;
  location: string | null;
  timestamp: string;
  category: string;
  title: string;
  message: string;
  priority: number;
  scenario: string;
}

export interface AlertItem {
  id: number;
  farm_id: number | null;
  farm_name: string | null;
  location: string | null;
  timestamp: string;
  alert_type: string;
  severity: string;
  title: string;
  message: string;
  factors: string;
  recommended_action: string;
  acknowledged: boolean;
  scenario: string;
}

export interface ListResponse<T> {
  scenario: string;
  count: number;
  items: T[];
}

export interface ScenarioResponse {
  scenario: string;
  label: string;
  options: { id: string; label: string }[];
}

export interface HistoryResponse {
  scenario: string;
  crop_health_trend: { date: string; value: number }[];
  disease_risk_trend: { date: string; value: number }[];
  water_usage: { date: string; value: number }[];
  yield_trend: { date: string; value: number }[];
  rainfall: { date: string; value: number }[];
  soil_moisture: { date: string; value: number }[];
  note: string;
}

export interface DataStats {
  dataset_name: string;
  label: string;
  source: string;
  records: number;
  columns: number;
  column_names: string[];
  missing_values: number;
  statistics: Record<string, Record<string, number | null>>;
  preview: Record<string, unknown>[];
  user_upload_records: number;
  uploads: Array<Record<string, string | number | null>>;
  disclaimer: string;
}

export interface ModelsResponse {
  ready: boolean;
  evaluation_note: string;
  disclaimer: string;
  disease: { metrics: Record<string, unknown>; metadata: Record<string, unknown> };
  irrigation: { metrics: Record<string, unknown>; metadata: Record<string, unknown> };
  yield: { metrics: Record<string, unknown>; metadata: Record<string, unknown> };
}
