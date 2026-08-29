from contextlib import asynccontextmanager
from pathlib import Path
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.api import dashboard, farms, health, history, ops, predict
from app.ai.loader import models_ready
from app.config.settings import settings
from app.core.exceptions import unhandled_exception_handler
from app.database.init_db import init_db
from app.database.seed import seed_if_empty
from app.database.session import SessionLocal


def ensure_models() -> None:
    if models_ready():
        return
    data_csv = Path(__file__).resolve().parents[2] / "data" / "synthetic_cropguard_dataset.csv"
    if not data_csv.exists():
        from ml.training.generate_dataset import generate, save

        save(generate())
    from ml.training.train_all import main as train_all

    train_all()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    ensure_models()
    db = SessionLocal()
    try:
        seed_if_empty(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="AI CropGuard API",
    description="Agricultural decision-support prototype for disease risk, irrigation and yield estimation.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(Exception, unhandled_exception_handler)

app.include_router(health.router)
app.include_router(dashboard.router)
app.include_router(farms.router)
app.include_router(predict.router)
app.include_router(ops.router)
app.include_router(history.router)


@app.get("/")
def root():
    return {
        "name": "AI CropGuard",
        "docs": "/docs",
        "health": "/api/health",
        "frontend": "http://localhost:5175",
        "backend": "http://127.0.0.1:8002",
    }
