"""Simple local explanations from feature deviation + global importances.

These explanations describe associations used by the model inputs.
They do not prove causality.
"""

from __future__ import annotations

from ml.catalog import CROPS, clip


IMPACT_RANK = {0: "LOW IMPACT", 1: "MEDIUM IMPACT", 2: "HIGH IMPACT"}


def _rank(score: float) -> str:
    if score >= 0.55:
        return IMPACT_RANK[2]
    if score >= 0.28:
        return IMPACT_RANK[1]
    return IMPACT_RANK[0]


def _factor(name: str, value: float, note: str, score: float) -> dict:
    return {
        "factor": name,
        "value": round(float(value), 2),
        "impact": _rank(score),
        "score": round(float(score), 3),
        "note": note,
    }


def explain_disease(payload: dict, probability: float) -> tuple[list[dict], str]:
    spec = CROPS.get(payload["crop"], CROPS["Rice"])
    humidity = float(payload["humidity"])
    rainfall = float(payload["rainfall"])
    moisture = float(payload["soil_moisture"])
    temp = float(payload["temperature"])
    pest = float(payload["pest_pressure"])
    age = float(payload["crop_age_days"])
    ph = float(payload["soil_ph"])

    factors = [
        _factor("Humidity", humidity, "Pathogen-favourable when elevated", clip((humidity - 55) / 35, 0, 1)),
        _factor("Rainfall", rainfall, "Recent rainfall supports wet-canopy risk", clip(rainfall / 12, 0, 1)),
        _factor("Soil moisture", moisture, "High moisture can elevate foliar/root risk", clip((moisture - 40) / 35, 0, 1)),
        _factor("Temperature", temp, "Many pathogens favour warm conditions", 1 - clip(abs(temp - 27) / 14, 0, 1) * 0.7),
        _factor("Pest pressure", pest, "Pest injury can increase disease entry", clip(pest / 80, 0, 1)),
        _factor("Crop age", age, "Later growth stages can be more exposed", clip(age / spec["growing_days"], 0, 1) * 0.6),
        _factor("Soil pH", ph, "pH far from crop optimum can add stress", clip(abs(ph - spec["opt_ph"]) / 2.2, 0, 1) * 0.7),
    ]
    factors.sort(key=lambda f: f["score"], reverse=True)
    top = [f["factor"].lower() for f in factors[:3] if f["score"] >= 0.25]
    if probability >= 0.55:
        text = (
            f"Estimated crop disease risk is elevated. "
            f"{', '.join(top) if top else 'Combined crop and weather conditions'} "
            "are the main associated factors in this estimate."
        )
    elif probability >= 0.32:
        text = (
            "Estimated crop disease risk is moderate. "
            "Current humidity, moisture and pest pressure should be monitored."
        )
    else:
        text = (
            "Estimated crop disease risk is currently low based on the supplied conditions. "
            "Continue routine field observation."
        )
    return factors, text


def explain_irrigation(payload: dict, mm: float) -> tuple[list[dict], str]:
    spec = CROPS.get(payload["crop"], CROPS["Rice"])
    moisture = float(payload["soil_moisture"])
    temp = float(payload["temperature"])
    rain = float(payload["rainfall"])
    expected = float(payload.get("expected_rainfall", 0))
    humidity = float(payload["humidity"])
    recent = float(payload.get("irrigation_amount", payload.get("recent_irrigation", 0)))

    deficit = clip((spec["opt_moisture"] - moisture) / 40, 0, 1)
    heat = clip((temp - 26) / 12, 0, 1)
    rain_relief = clip((rain + expected) / 18, 0, 1)
    factors = [
        _factor("Soil moisture", moisture, "Deficit versus crop-typical moisture", deficit),
        _factor("Temperature", temp, "Higher temperature increases evaporative demand", heat),
        _factor("Rainfall", rain, "Recent rain reduces irrigation need", rain_relief),
        _factor("Expected rainfall", expected, "Forecast rain can offset irrigation", clip(expected / 12, 0, 1)),
        _factor("Humidity", humidity, "Low humidity can increase water demand", clip((55 - humidity) / 35, 0, 1)),
        _factor("Recent irrigation", recent, "Recent application reduces additional need", clip(recent / 20, 0, 1)),
    ]
    factors.sort(key=lambda f: f["score"], reverse=True)
    if mm >= 18:
        text = (
            "Low soil moisture and high temperature are increasing the estimated irrigation requirement. "
            "This is a model-based millimetre estimate, not a field prescription."
        )
    elif mm >= 8:
        text = (
            "A moderate irrigation application is estimated. "
            "Check soil moisture in-field before scheduling water."
        )
    else:
        text = (
            "Estimated irrigation requirement is currently low. "
            "Recent rainfall or adequate soil moisture may already be meeting crop demand."
        )
    return factors, text


def explain_yield(payload: dict, y: float, category: str) -> tuple[list[dict], str]:
    spec = CROPS.get(payload["crop"], CROPS["Rice"])
    disease = float(payload.get("disease_probability", payload.get("disease_risk_score", 0)))
    if disease <= 1.5 and isinstance(payload.get("disease_risk"), str):
        mapping = {"LOW": 0.15, "MODERATE": 0.4, "HIGH": 0.7, "CRITICAL": 0.88}
        disease = mapping.get(str(payload["disease_risk"]).upper(), disease)
    moisture = float(payload["soil_moisture"])
    n = float(payload["soil_nitrogen"])
    p = float(payload["soil_phosphorus"])
    k = float(payload["soil_potassium"])
    rain = float(payload["rainfall"])
    irr = float(payload.get("irrigation", payload.get("irrigation_amount", 0)))
    temp = float(payload["temperature"])
    ph = float(payload["soil_ph"])

    nut = 1 - clip((n / spec["n_opt"] + p / spec["p_opt"] + k / spec["k_opt"]) / 3, 0, 1.2) / 1.2
    factors = [
        _factor("Disease risk", disease if disease <= 1 else disease / 100, "Elevated disease risk can reduce expected yield", clip(disease if disease <= 1 else disease / 100, 0, 1)),
        _factor("Soil moisture", moisture, "Moisture far from crop optimum can limit yield", clip(abs(moisture - spec["opt_moisture"]) / 35, 0, 1)),
        _factor("Nutrients (N)", n, "Nitrogen below typical range can limit growth", clip(abs(n - spec["n_opt"]) / spec["n_opt"], 0, 1)),
        _factor("Nutrients (P)", p, "Phosphorus availability can limit yield", clip(abs(p - spec["p_opt"]) / spec["p_opt"], 0, 1)),
        _factor("Nutrients (K)", k, "Potassium availability can limit yield", clip(abs(k - spec["k_opt"]) / spec["k_opt"], 0, 1)),
        _factor("Temperature", temp, "Heat or cold stress versus crop optimum", clip(abs(temp - spec["opt_temp"]) / 14, 0, 1)),
        _factor("Irrigation", irr, "Under- or over-irrigation can affect yield", clip(abs(irr - spec["water_need"]) / 16, 0, 1)),
        _factor("Rainfall", rain, "Rainfall contributes to water availability", clip(abs(rain - 4) / 12, 0, 1) * 0.6),
        _factor("Soil pH", ph, "pH outside the preferred range can limit nutrient uptake", clip(abs(ph - spec["opt_ph"]) / 2.2, 0, 1)),
    ]
    factors.sort(key=lambda f: f["score"], reverse=True)
    drivers = [f["factor"].lower() for f in factors[:2]]
    if category in {"POOR", "FAIR"}:
        text = (
            f"Expected yield is being reduced primarily by {' and '.join(drivers)}. "
            "This is an association from the demonstration model, not a proven field cause."
        )
    else:
        text = (
            f"Expected yield is in the {category.lower()} range for this crop under the supplied conditions. "
            "Nutrient status, moisture and disease risk remain the main associated drivers."
        )
    return factors, text
