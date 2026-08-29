from collections import defaultdict
from datetime import datetime

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.orm import Session

from app.ai.loader import load_metadata, load_metrics, models_ready
from app.database.models import (
    CropHealth,
    DiseasePrediction,
    Farm,
    IrrigationPrediction,
    SoilReading,
    WeatherReading,
    YieldPrediction,
)
from app.database.session import get_db
from app.services.data import dataset_stats, handle_upload
from app.services.scenario import get_scenario
from ml.catalog import SCENARIOS, apply_scenario_to_row

router = APIRouter(tags=["history-data-models"])


def _serialize_pred(p, kind: str) -> dict:
    base = {
        "id": p.id,
        "farm_id": p.farm_id,
        "timestamp": p.timestamp,
        "crop": p.crop,
        "scenario": p.scenario,
        "source": p.source,
    }
    if kind == "disease":
        base.update({"probability": p.probability, "risk_level": p.risk_level, "explanation": p.explanation})
    elif kind == "irrigation":
        base.update(
            {
                "irrigation_mm": p.irrigation_mm,
                "irrigation_level": p.irrigation_level,
                "water_litres": p.water_litres,
                "explanation": p.explanation,
            }
        )
    else:
        base.update(
            {
                "yield_t_ha": p.yield_t_ha,
                "yield_low": p.yield_low,
                "yield_high": p.yield_high,
                "yield_category": p.yield_category,
                "explanation": p.explanation,
            }
        )
    return base


@router.get("/api/disease-history")
def disease_history(db: Session = Depends(get_db)):
    rows = db.query(DiseasePrediction).order_by(DiseasePrediction.timestamp.desc()).limit(200).all()
    return [_serialize_pred(r, "disease") for r in rows]


@router.get("/api/irrigation-history")
def irrigation_history(db: Session = Depends(get_db)):
    rows = db.query(IrrigationPrediction).order_by(IrrigationPrediction.timestamp.desc()).limit(200).all()
    return [_serialize_pred(r, "irrigation") for r in rows]


@router.get("/api/yield-history")
def yield_history(db: Session = Depends(get_db)):
    rows = db.query(YieldPrediction).order_by(YieldPrediction.timestamp.desc()).limit(200).all()
    return [_serialize_pred(r, "yield") for r in rows]


@router.get("/api/history")
def history(
    crop: str | None = Query(default=None),
    location: str | None = Query(default=None),
    start: str | None = Query(default=None),
    end: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    scenario = get_scenario(db)
    farms = db.query(Farm).all()
    farm_by_id = {f.id: f for f in farms}
    allowed = set()
    for f in farms:
        if crop and f.crop and f.crop.name.lower() != crop.lower():
            continue
        if location and location.lower() not in f.location.lower():
            continue
        allowed.add(f.id)
    if crop or location:
        farm_ids = allowed
    else:
        farm_ids = set(farm_by_id)

    def in_range(ts):
        if start:
            try:
                if ts < datetime.fromisoformat(start):
                    return False
            except ValueError:
                pass
        if end:
            try:
                if ts > datetime.fromisoformat(end):
                    return False
            except ValueError:
                pass
        return True

    health = db.query(CropHealth).order_by(CropHealth.timestamp.asc()).all()
    weather = db.query(WeatherReading).order_by(WeatherReading.timestamp.asc()).all()
    soil = db.query(SoilReading).order_by(SoilReading.timestamp.asc()).all()

    def bucket(rows, attr, extra_filter=None):
        groups: dict[str, list[float]] = defaultdict(list)
        for r in rows:
            if r.farm_id not in farm_ids:
                continue
            if not in_range(r.timestamp):
                continue
            groups[r.timestamp.date().isoformat()].append(float(getattr(r, attr)))
        series = [{"date": k, "value": sum(v) / len(v)} for k, v in sorted(groups.items())]
        if scenario != "normal" and series:
            sc = SCENARIOS[scenario]
            for row in series[-14:]:
                if attr == "health_score":
                    row["value"] = max(15, row["value"] - (8 if scenario != "normal" else 0) - (12 if scenario == "poor" else 0))
                elif attr == "rainfall":
                    row["value"] *= sc["rainfall_mult"]
                elif attr == "soil_moisture":
                    row["value"] = max(5, min(95, row["value"] + sc["moisture_delta"]))
                elif attr == "irrigation_amount":
                    row["value"] = max(0, row["value"] + sc["irrigation_delta"])
                elif attr == "humidity":
                    row["value"] = max(15, min(99, row["value"] + sc["humidity_delta"]))
        return series

    disease_hist = db.query(DiseasePrediction).filter(DiseasePrediction.source == "DEMO").all()
    disease_series_groups: dict[str, list[float]] = defaultdict(list)
    for r in disease_hist:
        if r.farm_id and r.farm_id not in farm_ids:
            continue
        mapping = {"LOW": 0.15, "MODERATE": 0.4, "HIGH": 0.7, "CRITICAL": 0.9}
        disease_series_groups[r.timestamp.date().isoformat()].append(mapping.get(r.risk_level, r.probability))

    # Daily disease proxy from humidity/moisture in weather+soil
    humidity_series = bucket(weather, "humidity")

    return {
        "scenario": scenario,
        "filters": {"crop": crop, "location": location, "start": start, "end": end},
        "crop_health_trend": bucket(health, "health_score"),
        "disease_risk_trend": humidity_series,
        "water_usage": bucket(health, "irrigation_amount"),
        "yield_trend": _yield_trend(db, farm_ids),
        "rainfall": bucket(weather, "rainfall"),
        "soil_moisture": bucket(soil, "soil_moisture"),
        "note": "Historical series use the synthetic demonstration dataset. Recent days reflect the active demo scenario overlay where appropriate.",
    }


def _yield_trend(db: Session, farm_ids: set[int]) -> list[dict]:
    rows = db.query(YieldPrediction).filter(YieldPrediction.source == "DEMO").order_by(YieldPrediction.timestamp.asc()).all()
    groups: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        if r.farm_id and r.farm_id not in farm_ids:
            continue
        groups[r.timestamp.date().isoformat()].append(float(r.yield_t_ha))
    if groups:
        return [{"date": k, "value": sum(v) / len(v)} for k, v in sorted(groups.items())]
    # Fallback: derive a coarse series from crop health * typical scale
    health = db.query(CropHealth).order_by(CropHealth.timestamp.asc()).all()
    g2: dict[str, list[float]] = defaultdict(list)
    for r in health:
        if r.farm_id not in farm_ids:
            continue
        g2[r.timestamp.date().isoformat()].append(r.health_score / 20.0)
    return [{"date": k, "value": sum(v) / len(v)} for k, v in sorted(g2.items())][-60:]


@router.get("/api/data/stats")
def data_stats(db: Session = Depends(get_db)):
    return dataset_stats(db)


@router.post("/api/data/upload")
async def data_upload(file: UploadFile = File(...), db: Session = Depends(get_db)):
    return await handle_upload(db, file)


@router.get("/api/models")
def models_info():
    return {
        "ready": models_ready(),
        "evaluation_note": "Evaluation performed on synthetic demonstration data.",
        "disclaimer": (
            "These metrics describe performance on held-out synthetic records. "
            "They are not real-world agricultural accuracy."
        ),
        "disease": {"metrics": load_metrics("disease"), "metadata": load_metadata("disease")},
        "irrigation": {"metrics": load_metrics("irrigation"), "metadata": load_metadata("irrigation")},
        "yield": {"metrics": load_metrics("yield"), "metadata": load_metadata("yield")},
    }
