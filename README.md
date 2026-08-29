# AI CropGuard

AI-powered agricultural decision-support prototype for crop disease **risk**, irrigation requirement, and yield estimation.

This is a standalone project. It does not depend on AI FloodSafe, AI WaterWise, or any other application.

**Dataset label:** SYNTHETIC DEMONSTRATION DATA

Demonstration geography: Telangana, India.

## What it does

Crop + soil + weather + farm conditions → disease risk → irrigation requirement → expected yield → risk analysis → actionable recommendations.

It is a research/academic prototype. It does **not** diagnose biological diseases, replace agronomists, or claim to solve the SDGs.

## Ports (fixed)

| Surface | URL |
| --- | --- |
| Frontend | http://localhost:5175 |
| Backend | http://127.0.0.1:8002 |
| Swagger | http://127.0.0.1:8002/docs |

Do not use 5173, 5174, 8000, or 8001. Those ports are reserved for other projects. If 5175 or 8002 is occupied, free the port rather than changing this application's configuration.

## Quick start

### 1. Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python -m ml.training.generate_dataset
python -m ml.training.train_all
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8002
```

On first API start, the app creates `cropguard.db`, trains models if they are missing, and seeds demonstration farms if the database is empty.

### 2. Frontend

```powershell
cd frontend
npm install
npm run dev -- --port 5175
```

Open http://localhost:5175

The frontend API base URL is `http://127.0.0.1:8002` (`frontend/.env` → `VITE_API_URL`).

## Project layout

```
frontend/     React + TypeScript + Vite + Tailwind
backend/      FastAPI + SQLAlchemy + SQLite + scikit-learn
data/         Synthetic demonstration CSV
docs/         Architecture, models, dataset, SDG, API, roadmap, limitations
```

## Documentation

- [ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [AI_MODEL.md](docs/AI_MODEL.md)
- [DATASET.md](docs/DATASET.md)
- [SDG.md](docs/SDG.md)
- [API.md](docs/API.md)
- [ROADMAP.md](docs/ROADMAP.md)
- [LIMITATIONS.md](docs/LIMITATIONS.md)

## Honesty

Evaluation metrics are computed on held-out **synthetic** records. They are not real-world agricultural accuracy and must not be presented as field-validated performance.
