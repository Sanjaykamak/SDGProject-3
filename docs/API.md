# API

Base URL: `http://127.0.0.1:8002`  
Interactive docs: `http://127.0.0.1:8002/docs`

All JSON endpoints use Pydantic request bodies where applicable. Validation errors return HTTP 422. Domain errors return HTTP 400/404 with a `detail` string.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Liveness |
| GET | `/api/dashboard` | KPIs, charts, farm table, insights |
| GET | `/api/farms` | Demonstration farms |
| GET | `/api/crops` | Crop catalogue |
| GET | `/api/crop-health` | Current health rows (`crop`, `location`, `risk` filters) |
| POST | `/api/predict-disease` | Disease-risk inference (stored) |
| POST | `/api/predict-irrigation` | Irrigation inference (stored) |
| POST | `/api/predict-yield` | Yield inference (stored) |
| GET | `/api/disease-history` | Stored disease predictions |
| GET | `/api/irrigation-history` | Stored irrigation predictions |
| GET | `/api/yield-history` | Stored yield predictions |
| GET | `/api/map` | Leaflet marker payload |
| GET | `/api/recommendations` | Scenario-specific recommendations |
| GET | `/api/alerts` | Scenario-specific alerts |
| POST | `/api/alerts` | Create an alert |
| POST | `/api/alerts/{id}/acknowledge` | Acknowledge an alert |
| GET | `/api/history` | Time-series analytics |
| POST | `/api/data/upload` | CSV upload (max 5 MB) |
| GET | `/api/data/stats` | Dataset statistics |
| GET | `/api/models` | Metrics and metadata |
| GET | `/api/scenario` | Active demo scenario |
| POST | `/api/scenario` | Apply a demo scenario |

## CORS

`Access-Control-Allow-Origin` is limited to `http://localhost:5175`.
