# Architecture

AI CropGuard is a local three-tier application:

1. React UI on port **5175**
2. FastAPI service on port **8002**
3. SQLite database `backend/cropguard.db`

## Request flow

```
Browser (localhost:5175)
  → REST JSON (127.0.0.1:8002)
    → SQLAlchemy / SQLite
    → scikit-learn pipelines (joblib)
```

The UI never hard-codes dashboard KPIs. Pages load from `/api/*`.

## Backend modules

| Path | Role |
| --- | --- |
| `app/main.py` | FastAPI app, CORS, lifespan seed |
| `app/config/settings.py` | Ports, DB URL, CORS origin |
| `app/database/models.py` | ORM tables |
| `app/database/seed.py` | Demo farms + historical readings |
| `app/services/prediction.py` | Model inference + persistence |
| `app/services/snapshot.py` | Scenario-adjusted current farm state |
| `app/services/alerts.py` | Alert and recommendation rebuild |
| `app/analytics/dashboard.py` | KPI aggregation |
| `ml/training/` | Dataset generation and model training |

## Database

SQLite file: `cropguard.db` (this project only).

Tables: `farms`, `crops`, `soil_readings`, `weather_readings`, `crop_health`, `disease_predictions`, `irrigation_predictions`, `yield_predictions`, `alerts`, `recommendations`, `historical_events`, `users`, `data_uploads`, `uploaded_records`, `app_state`.

## Scenario system

`POST /api/scenario` updates `app_state`, reapplies crop/weather modifiers, re-runs the three models for every farm, and regenerates alerts and recommendations. Changing the scenario therefore changes dashboard, map, crop health, alerts and recommendations — not only a label.

## CORS

Allowed origin: `http://localhost:5175` only.

## Isolation

No imports, databases, or ports are shared with other SDG applications.
