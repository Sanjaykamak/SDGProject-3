from __future__ import annotations

import json
from datetime import datetime, timezone

import pandas as pd
from sqlalchemy.orm import Session

from app.ai.explain import explain_disease, explain_irrigation, explain_yield
from app.ai.loader import load_metadata, load_metrics, load_model
from app.database.models import DiseasePrediction, IrrigationPrediction, YieldPrediction
from ml.catalog import CROPS, clip, irrigation_level_from_mm, mm_to_litres, yield_category


DISCLAIMER = (
    "Model-based estimate from a synthetic demonstration prototype. "
    "Does not replace professional agricultural advice or field inspection."
)


def _proba_high_or_worse(pipe, X: pd.DataFrame) -> float:
    proba = pipe.predict_proba(X)[0]
    classes = list(pipe.named_steps["model"].classes_)
    mapping = dict(zip(classes, proba))
    return float(mapping.get("HIGH", 0.0) + mapping.get("CRITICAL", 0.0) + 0.5 * mapping.get("MODERATE", 0.0))


def predict_disease(db: Session, payload: dict, scenario: str = "normal", persist: bool = True) -> dict:
    pipe = load_model("disease_model")
    X = pd.DataFrame(
        [
            {
                "crop": payload["crop"],
                "crop_age_days": payload["crop_age_days"],
                "temperature": payload["temperature"],
                "humidity": payload["humidity"],
                "rainfall": payload["rainfall"],
                "soil_moisture": payload["soil_moisture"],
                "soil_ph": payload["soil_ph"],
                "soil_nitrogen": payload["soil_nitrogen"],
                "soil_phosphorus": payload["soil_phosphorus"],
                "soil_potassium": payload["soil_potassium"],
                "pest_pressure": payload["pest_pressure"],
            }
        ]
    )
    label = str(pipe.predict(X)[0])
    classes = list(pipe.named_steps["model"].classes_)
    proba_row = dict(zip(classes, pipe.predict_proba(X)[0]))
    probability = float(
        proba_row.get("CRITICAL", 0.0)
        + proba_row.get("HIGH", 0.0)
        + 0.4 * proba_row.get("MODERATE", 0.0)
    )
    probability = clip(probability, 0.02, 0.99)
    risk = label
    factors, explanation = explain_disease(payload, probability)
    action = _disease_action(risk)
    stored_id = None
    if persist:
        rec = DiseasePrediction(
            farm_id=payload.get("farm_id"),
            timestamp=datetime.now(timezone.utc),
            crop=payload["crop"],
            probability=probability,
            risk_level=risk,
            factors_json=json.dumps(factors),
            explanation=explanation,
            recommended_action=action,
            scenario=scenario,
            source="USER" if not payload.get("farm_id") else "DEMO",
        )
        db.add(rec)
        db.commit()
        db.refresh(rec)
        stored_id = rec.id
    return {
        "probability": round(probability, 4),
        "risk_level": risk,
        "factors": factors,
        "explanation": explanation,
        "recommended_action": action,
        "stored_id": stored_id,
        "disclaimer": DISCLAIMER,
    }


def predict_irrigation(db: Session, payload: dict, scenario: str = "normal", persist: bool = True) -> dict:
    pipe = load_model("irrigation_model")
    et = clip(
        float(payload["temperature"]) * 0.18
        + float(payload.get("wind_speed", 2.5)) * 0.35
        - float(payload["humidity"]) * 0.02,
        1,
        18,
    )
    X = pd.DataFrame(
        [
            {
                "crop": payload["crop"],
                "crop_age_days": payload["crop_age_days"],
                "temperature": payload["temperature"],
                "humidity": payload["humidity"],
                "rainfall": payload["rainfall"],
                "soil_moisture": payload["soil_moisture"],
                "soil_type": payload.get("soil_type", "Loam"),
                "farm_area": payload["farm_area"],
                "irrigation_amount": payload.get("irrigation_amount", 0),
                "expected_rainfall": payload.get("expected_rainfall", 0),
                "wind_speed": payload.get("wind_speed", 2.5),
                "evapotranspiration": et,
            }
        ]
    )
    mm = float(pipe.predict(X)[0])
    mm = clip(mm, 0, 45)
    level = irrigation_level_from_mm(mm)
    area = float(payload["farm_area"])
    litres = mm_to_litres(mm, area)
    current = float(payload.get("irrigation_amount", 0))
    saving_mm = max(0.0, current - mm)
    saving_l = mm_to_litres(saving_mm, area)
    factors, explanation = explain_irrigation(payload, mm)
    if saving_mm > 1:
        water_note = (
            f"Estimated potential water saving: {saving_mm:.1f} mm "
            f"({saving_l:,.0f} litres for {area:.2f} ha) if current irrigation is reduced to the model estimate. "
            "This is an estimate, not a guarantee of water saved."
        )
    elif mm > current + 2:
        extra = mm - current
        water_note = (
            f"Estimated additional irrigation of {extra:.1f} mm "
            f"({mm_to_litres(extra, area):,.0f} litres) may be needed relative to the recent application."
        )
    else:
        water_note = "Current irrigation is close to the model estimate. Review in-field soil moisture before changing schedules."
    stored_id = None
    if persist:
        rec = IrrigationPrediction(
            farm_id=payload.get("farm_id"),
            timestamp=datetime.now(timezone.utc),
            crop=payload["crop"],
            irrigation_mm=mm,
            irrigation_level=level,
            water_litres=litres,
            current_irrigation_mm=current,
            potential_saving_mm=saving_mm,
            potential_saving_litres=saving_l,
            factors_json=json.dumps(factors),
            explanation=explanation,
            water_saving_note=water_note,
            scenario=scenario,
            source="USER" if not payload.get("farm_id") else "DEMO",
        )
        db.add(rec)
        db.commit()
        db.refresh(rec)
        stored_id = rec.id
    return {
        "irrigation_mm": round(mm, 2),
        "irrigation_level": level,
        "water_litres": round(litres, 1),
        "farm_area": area,
        "current_irrigation_mm": round(current, 2),
        "potential_saving_mm": round(saving_mm, 2),
        "potential_saving_litres": round(saving_l, 1),
        "factors": factors,
        "explanation": explanation,
        "water_saving_note": water_note,
        "stored_id": stored_id,
        "disclaimer": DISCLAIMER,
    }


def predict_yield(db: Session, payload: dict, scenario: str = "normal", persist: bool = True) -> dict:
    pipe = load_model("yield_model")
    meta = load_metadata("yield_model")
    metrics = load_metrics("yield_model")
    residual = float(meta.get("residual_p80") or metrics.get("residual_p80") or 0.35)
    mapping = {"LOW": 0.18, "MODERATE": 0.42, "HIGH": 0.68, "CRITICAL": 0.86}
    disease_p = payload.get("disease_probability")
    if disease_p is None:
        disease_p = mapping.get(str(payload.get("disease_risk", "MODERATE")).upper(), 0.4)
    spec = CROPS[payload["crop"]]
    prev = payload.get("previous_yield") or spec["yield_base"]
    X = pd.DataFrame(
        [
            {
                "crop": payload["crop"],
                "farm_area": payload["farm_area"],
                "crop_age_days": payload["crop_age_days"],
                "temperature": payload["temperature"],
                "rainfall": payload["rainfall"],
                "soil_moisture": payload["soil_moisture"],
                "soil_ph": payload["soil_ph"],
                "soil_nitrogen": payload["soil_nitrogen"],
                "soil_phosphorus": payload["soil_phosphorus"],
                "soil_potassium": payload["soil_potassium"],
                "disease_probability": disease_p,
                "irrigation_amount": payload.get("irrigation", payload.get("irrigation_amount", 0)),
                "previous_yield": prev,
            }
        ]
    )
    y = float(pipe.predict(X)[0])
    y = clip(y, spec["yield_min"] * 0.8, spec["yield_max"] * 1.05)
    low = max(spec["yield_min"] * 0.7, y - residual)
    high = min(spec["yield_max"] * 1.08, y + residual)
    cat = yield_category(payload["crop"], y)
    area = float(payload["farm_area"])
    total = y * area
    payload_ex = dict(payload)
    payload_ex["disease_probability"] = disease_p
    factors, explanation = explain_yield(payload_ex, y, cat)
    action = _yield_action(cat, factors)
    range_method = metrics.get(
        "range_method",
        "Range uses the 80th-percentile absolute residual from the synthetic test set, not a confidence interval.",
    )
    stored_id = None
    if persist:
        rec = YieldPrediction(
            farm_id=payload.get("farm_id"),
            timestamp=datetime.now(timezone.utc),
            crop=payload["crop"],
            yield_t_ha=y,
            yield_low=low,
            yield_high=high,
            total_production_t=total,
            yield_category=cat,
            factors_json=json.dumps(factors),
            explanation=explanation,
            recommended_action=action,
            scenario=scenario,
            source="USER" if not payload.get("farm_id") else "DEMO",
        )
        db.add(rec)
        db.commit()
        db.refresh(rec)
        stored_id = rec.id
    return {
        "yield_t_ha": round(y, 3),
        "yield_low": round(low, 3),
        "yield_high": round(high, 3),
        "total_production_t": round(total, 3),
        "yield_category": cat,
        "farm_area": area,
        "factors": factors,
        "explanation": explanation,
        "recommended_action": action,
        "range_method": range_method,
        "stored_id": stored_id,
        "disclaimer": DISCLAIMER,
    }


def _disease_action(risk: str) -> str:
    if risk == "CRITICAL":
        return (
            "Inspect this crop for visible signs of disease and consider professional agricultural assessment. "
            "Avoid assuming a specific pathogen without laboratory or expert confirmation."
        )
    if risk == "HIGH":
        return "Monitor the crop closely because estimated disease risk is elevated. Walk the field and record symptoms."
    if risk == "MODERATE":
        return "Increase scouting frequency and keep canopy humidity in mind when planning irrigation."
    return "Continue routine monitoring. Estimated disease risk is currently low."


def _yield_action(category: str, factors: list[dict]) -> str:
    top = factors[0]["factor"] if factors else "crop conditions"
    if category in {"POOR", "FAIR"}:
        if "Nutrient" in top:
            return "Consider soil nutrient testing because nutrient levels may be limiting expected yield."
        if "Disease" in top:
            return "Review disease-risk conditions; expected yield is being pulled down in the demonstration model by elevated risk."
        if "moisture" in top.lower():
            return "Review irrigation scheduling; soil moisture appears away from the crop-typical range."
        return f"Review {top.lower()} first; it is the strongest associated limiter in this estimate."
    return "Maintain current agronomic practices and keep monitoring water, nutrients and disease risk."
