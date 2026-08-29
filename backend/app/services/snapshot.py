from __future__ import annotations

import json
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.database.models import (
    CropHealth,
    DiseasePrediction,
    Farm,
    IrrigationPrediction,
    SoilReading,
    WeatherReading,
    YieldPrediction,
)
from app.services.alerts import rebuild_alerts_and_recommendations
from app.services.prediction import predict_disease, predict_irrigation, predict_yield
from ml.catalog import apply_scenario_to_row


_SNAPSHOT_CACHE: dict[str, list[dict]] = {}


def latest_row_for_farm(db: Session, farm: Farm) -> dict | None:
    soil = (
        db.query(SoilReading)
        .filter(SoilReading.farm_id == farm.id)
        .order_by(SoilReading.timestamp.desc())
        .first()
    )
    weather = (
        db.query(WeatherReading)
        .filter(WeatherReading.farm_id == farm.id)
        .order_by(WeatherReading.timestamp.desc())
        .first()
    )
    health = (
        db.query(CropHealth)
        .filter(CropHealth.farm_id == farm.id)
        .order_by(CropHealth.timestamp.desc())
        .first()
    )
    if not (soil and weather and health):
        return None
    crop_name = farm.crop.name if farm.crop else "Rice"
    return {
        "farm_id": farm.id,
        "crop": crop_name,
        "crop_age_days": health.crop_age_days,
        "farm_area": farm.farm_area_hectares,
        "temperature": weather.temperature,
        "humidity": weather.humidity,
        "rainfall": weather.rainfall,
        "wind_speed": weather.wind_speed,
        "expected_rainfall": weather.expected_rainfall,
        "soil_moisture": soil.soil_moisture,
        "soil_ph": soil.soil_ph,
        "soil_nitrogen": soil.soil_nitrogen,
        "soil_phosphorus": soil.soil_phosphorus,
        "soil_potassium": soil.soil_potassium,
        "soil_type": soil.soil_type or farm.soil_type,
        "irrigation_amount": health.irrigation_amount or 8.0,
        "pest_pressure": health.pest_pressure,
        "previous_yield": health.previous_yield
        or (farm.crop.typical_yield_min * 0.2 + farm.crop.typical_yield_max * 0.45 if farm.crop else 3.0),
        "base_health_score": health.health_score,
        "base_health_status": health.health_status,
    }


def build_farm_snapshots(db: Session, scenario: str, force: bool = False) -> list[dict]:
    if not force and scenario in _SNAPSHOT_CACHE:
        return _SNAPSHOT_CACHE[scenario]
    reconstructed = _from_persisted(db, scenario)
    if reconstructed and not force:
        _SNAPSHOT_CACHE[scenario] = reconstructed
        return reconstructed
    farms = db.query(Farm).all()
    snaps = []
    for farm in farms:
        row = latest_row_for_farm(db, farm)
        if not row:
            continue
        adj = apply_scenario_to_row(row, scenario)
        disease = predict_disease(db, adj, scenario=scenario, persist=False)
        irr = predict_irrigation(db, adj, scenario=scenario, persist=False)
        y_in = dict(adj)
        y_in["irrigation"] = irr["irrigation_mm"]
        y_in["disease_probability"] = disease["probability"]
        y_in["disease_risk"] = disease["risk_level"]
        yld = predict_yield(db, y_in, scenario=scenario, persist=False)
        health_score = max(
            15.0,
            min(
                97.0,
                row["base_health_score"]
                - (0 if scenario == "normal" else 8)
                - (12 if disease["risk_level"] in {"HIGH", "CRITICAL"} else 0)
                - (10 if irr["irrigation_level"] == "URGENT" else 0)
                - (14 if scenario == "poor" else 0)
                - (8 if scenario == "heat" else 0),
            ),
        )
        if health_score >= 78:
            status = "HEALTHY"
        elif health_score >= 62:
            status = "WATCH"
        elif health_score >= 45:
            status = "STRESSED"
        else:
            status = "CRITICAL"
        snaps.append(
            {
                **adj,
                "farm_name": farm.name,
                "location": farm.location,
                "district": farm.district,
                "latitude": farm.latitude,
                "longitude": farm.longitude,
                "soil_type": farm.soil_type,
                "farm_area_hectares": farm.farm_area_hectares,
                "disease_probability": disease["probability"],
                "disease_risk": disease["risk_level"],
                "disease_factors": disease["factors"],
                "disease_explanation": disease["explanation"],
                "irrigation_mm": irr["irrigation_mm"],
                "irrigation_level": irr["irrigation_level"],
                "water_litres": irr["water_litres"],
                "potential_saving_mm": irr["potential_saving_mm"],
                "potential_saving_litres": irr["potential_saving_litres"],
                "irrigation_explanation": irr["explanation"],
                "water_saving_note": irr["water_saving_note"],
                "yield_t_ha": yld["yield_t_ha"],
                "yield_low": yld["yield_low"],
                "yield_high": yld["yield_high"],
                "total_production_t": yld["total_production_t"],
                "yield_category": yld["yield_category"],
                "yield_explanation": yld["explanation"],
                "health_score": round(health_score, 2),
                "health_status": status,
                "status": _overall_status(disease["risk_level"], irr["irrigation_level"], status, yld["yield_category"]),
            }
        )
    _SNAPSHOT_CACHE[scenario] = snaps
    return snaps


def persist_scenario_outputs(db: Session, snaps: list[dict], scenario: str) -> None:
    now = datetime.now(timezone.utc)
    db.query(DiseasePrediction).filter(DiseasePrediction.scenario == scenario, DiseasePrediction.source == "DEMO").delete()
    db.query(IrrigationPrediction).filter(IrrigationPrediction.scenario == scenario, IrrigationPrediction.source == "DEMO").delete()
    db.query(YieldPrediction).filter(YieldPrediction.scenario == scenario, YieldPrediction.source == "DEMO").delete()
    for snap in snaps:
        db.add(
            DiseasePrediction(
                farm_id=snap["farm_id"],
                timestamp=now,
                crop=snap["crop"],
                probability=snap["disease_probability"],
                risk_level=snap["disease_risk"],
                factors_json=json.dumps(snap["disease_factors"]),
                explanation=snap["disease_explanation"],
                recommended_action="Inspect crop if risk is elevated.",
                scenario=scenario,
                source="DEMO",
            )
        )
        db.add(
            IrrigationPrediction(
                farm_id=snap["farm_id"],
                timestamp=now,
                crop=snap["crop"],
                irrigation_mm=snap["irrigation_mm"],
                irrigation_level=snap["irrigation_level"],
                water_litres=snap["water_litres"],
                current_irrigation_mm=snap.get("irrigation_amount", 0),
                potential_saving_mm=snap["potential_saving_mm"],
                potential_saving_litres=snap["potential_saving_litres"],
                factors_json="[]",
                explanation=snap["irrigation_explanation"],
                water_saving_note=snap["water_saving_note"],
                scenario=scenario,
                source="DEMO",
            )
        )
        db.add(
            YieldPrediction(
                farm_id=snap["farm_id"],
                timestamp=now,
                crop=snap["crop"],
                yield_t_ha=snap["yield_t_ha"],
                yield_low=snap["yield_low"],
                yield_high=snap["yield_high"],
                total_production_t=snap["total_production_t"],
                yield_category=snap["yield_category"],
                factors_json="[]",
                explanation=snap["yield_explanation"],
                recommended_action="",
                scenario=scenario,
                source="DEMO",
            )
        )
    db.commit()
    rebuild_alerts_and_recommendations(db, snaps, scenario)
    _SNAPSHOT_CACHE[scenario] = snaps


def _from_persisted(db: Session, scenario: str) -> list[dict]:
    farms = db.query(Farm).all()
    diseases = {
        p.farm_id: p
        for p in db.query(DiseasePrediction).filter(
            DiseasePrediction.scenario == scenario, DiseasePrediction.source == "DEMO"
        )
    }
    irrs = {
        p.farm_id: p
        for p in db.query(IrrigationPrediction).filter(
            IrrigationPrediction.scenario == scenario, IrrigationPrediction.source == "DEMO"
        )
    }
    yields = {
        p.farm_id: p
        for p in db.query(YieldPrediction).filter(
            YieldPrediction.scenario == scenario, YieldPrediction.source == "DEMO"
        )
    }
    if not farms or any(f.id not in diseases or f.id not in irrs or f.id not in yields for f in farms):
        return []
    snaps = []
    for farm in farms:
        row = latest_row_for_farm(db, farm)
        if not row:
            return []
        adj = apply_scenario_to_row(row, scenario)
        disease = diseases[farm.id]
        irr = irrs[farm.id]
        yld = yields[farm.id]
        health_score = max(
            15.0,
            min(
                97.0,
                row["base_health_score"]
                - (0 if scenario == "normal" else 8)
                - (12 if disease.risk_level in {"HIGH", "CRITICAL"} else 0)
                - (10 if irr.irrigation_level == "URGENT" else 0)
                - (14 if scenario == "poor" else 0)
                - (8 if scenario == "heat" else 0),
            ),
        )
        if health_score >= 78:
            status = "HEALTHY"
        elif health_score >= 62:
            status = "WATCH"
        elif health_score >= 45:
            status = "STRESSED"
        else:
            status = "CRITICAL"
        snaps.append(
            {
                **adj,
                "farm_name": farm.name,
                "location": farm.location,
                "district": farm.district,
                "latitude": farm.latitude,
                "longitude": farm.longitude,
                "soil_type": farm.soil_type,
                "farm_area_hectares": farm.farm_area_hectares,
                "disease_probability": disease.probability,
                "disease_risk": disease.risk_level,
                "disease_factors": json.loads(disease.factors_json or "[]"),
                "disease_explanation": disease.explanation,
                "irrigation_mm": irr.irrigation_mm,
                "irrigation_level": irr.irrigation_level,
                "water_litres": irr.water_litres,
                "potential_saving_mm": irr.potential_saving_mm,
                "potential_saving_litres": irr.potential_saving_litres,
                "irrigation_explanation": irr.explanation,
                "water_saving_note": irr.water_saving_note,
                "yield_t_ha": yld.yield_t_ha,
                "yield_low": yld.yield_low,
                "yield_high": yld.yield_high,
                "total_production_t": yld.total_production_t,
                "yield_category": yld.yield_category,
                "yield_explanation": yld.explanation,
                "health_score": round(health_score, 2),
                "health_status": status,
                "status": _overall_status(disease.risk_level, irr.irrigation_level, status, yld.yield_category),
            }
        )
    return snaps


def _overall_status(disease: str, irr: str, health: str, ycat: str) -> str:
    if disease == "CRITICAL" or health == "CRITICAL" or irr == "URGENT":
        return "CRITICAL"
    if disease == "HIGH" or health == "STRESSED" or irr == "HIGH" or ycat == "POOR":
        return "ATTENTION"
    if disease == "MODERATE" or health == "WATCH" or ycat == "FAIR":
        return "WATCH"
    return "STABLE"
