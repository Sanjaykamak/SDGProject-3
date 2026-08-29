"""Shared crop catalogue and agronomic parameter ranges for AI CropGuard.

Values are demonstration ranges inspired by typical Indian field crops.
They are not official government statistics.
"""

from __future__ import annotations

CROPS: dict[str, dict] = {
    "Rice": {
        "yield_base": 4.6,
        "yield_min": 2.0,
        "yield_max": 7.2,
        "opt_temp": 28.0,
        "opt_moisture": 58.0,
        "opt_ph": 6.5,
        "water_need": 8.5,
        "disease_humidity_sens": 1.25,
        "growing_days": 130,
        "soil_types": ["Clay", "Clay Loam"],
        "n_opt": 55,
        "p_opt": 28,
        "k_opt": 38,
    },
    "Wheat": {
        "yield_base": 3.3,
        "yield_min": 1.4,
        "yield_max": 5.2,
        "opt_temp": 22.0,
        "opt_moisture": 40.0,
        "opt_ph": 6.8,
        "water_need": 4.2,
        "disease_humidity_sens": 0.95,
        "growing_days": 120,
        "soil_types": ["Loam", "Sandy Loam"],
        "n_opt": 48,
        "p_opt": 24,
        "k_opt": 32,
    },
    "Maize": {
        "yield_base": 5.4,
        "yield_min": 2.2,
        "yield_max": 8.5,
        "opt_temp": 27.0,
        "opt_moisture": 45.0,
        "opt_ph": 6.4,
        "water_need": 5.8,
        "disease_humidity_sens": 1.0,
        "growing_days": 105,
        "soil_types": ["Loam", "Sandy Loam"],
        "n_opt": 60,
        "p_opt": 30,
        "k_opt": 40,
    },
    "Cotton": {
        "yield_base": 2.1,
        "yield_min": 0.8,
        "yield_max": 3.4,
        "opt_temp": 30.0,
        "opt_moisture": 38.0,
        "opt_ph": 7.0,
        "water_need": 5.0,
        "disease_humidity_sens": 0.9,
        "growing_days": 165,
        "soil_types": ["Black Cotton", "Clay Loam"],
        "n_opt": 42,
        "p_opt": 22,
        "k_opt": 36,
    },
    "Tomato": {
        "yield_base": 22.0,
        "yield_min": 8.0,
        "yield_max": 38.0,
        "opt_temp": 26.0,
        "opt_moisture": 48.0,
        "opt_ph": 6.3,
        "water_need": 6.4,
        "disease_humidity_sens": 1.35,
        "growing_days": 85,
        "soil_types": ["Loam", "Sandy Loam"],
        "n_opt": 70,
        "p_opt": 40,
        "k_opt": 55,
    },
    "Chilli": {
        "yield_base": 11.5,
        "yield_min": 4.0,
        "yield_max": 18.0,
        "opt_temp": 27.0,
        "opt_moisture": 42.0,
        "opt_ph": 6.5,
        "water_need": 5.2,
        "disease_humidity_sens": 1.2,
        "growing_days": 110,
        "soil_types": ["Loam", "Red Sandy"],
        "n_opt": 50,
        "p_opt": 28,
        "k_opt": 42,
    },
    "Groundnut": {
        "yield_base": 2.0,
        "yield_min": 0.7,
        "yield_max": 3.6,
        "opt_temp": 29.0,
        "opt_moisture": 36.0,
        "opt_ph": 6.6,
        "water_need": 4.0,
        "disease_humidity_sens": 0.85,
        "growing_days": 115,
        "soil_types": ["Sandy Loam", "Red Sandy"],
        "n_opt": 28,
        "p_opt": 36,
        "k_opt": 30,
    },
    "Sugarcane": {
        "yield_base": 72.0,
        "yield_min": 40.0,
        "yield_max": 105.0,
        "opt_temp": 30.0,
        "opt_moisture": 62.0,
        "opt_ph": 6.8,
        "water_need": 10.5,
        "disease_humidity_sens": 0.8,
        "growing_days": 330,
        "soil_types": ["Clay Loam", "Alluvial"],
        "n_opt": 80,
        "p_opt": 32,
        "k_opt": 60,
    },
}

CROP_NAMES = list(CROPS.keys())

DEMO_FARMS = [
    {"name": "Sangareddy Rice Belt", "location": "Sangareddy", "lat": 17.6244, "lon": 78.0867, "crop": "Rice", "area": 3.2, "profile": "wet"},
    {"name": "Medak Maize Cluster", "location": "Medak", "lat": 18.0456, "lon": 78.2610, "crop": "Maize", "area": 4.1, "profile": "balanced"},
    {"name": "Nizamabad Cane Fields", "location": "Nizamabad", "lat": 18.6725, "lon": 78.0941, "crop": "Sugarcane", "area": 6.5, "profile": "wet"},
    {"name": "Karimnagar Cotton Tract", "location": "Karimnagar", "lat": 18.4386, "lon": 79.1288, "crop": "Cotton", "area": 5.0, "profile": "dry"},
    {"name": "Warangal Chilli Gardens", "location": "Warangal", "lat": 17.9784, "lon": 79.5941, "crop": "Chilli", "area": 2.4, "profile": "disease"},
    {"name": "Khammam Paddy Blocks", "location": "Khammam", "lat": 17.2473, "lon": 80.1514, "crop": "Rice", "area": 4.8, "profile": "balanced"},
    {"name": "Nalgonda Groundnut Patch", "location": "Nalgonda", "lat": 17.0575, "lon": 79.2670, "crop": "Groundnut", "area": 3.6, "profile": "dry"},
    {"name": "Mahbubnagar Cotton Fields", "location": "Mahbubnagar", "lat": 16.7488, "lon": 78.0035, "crop": "Cotton", "area": 4.4, "profile": "dry"},
    {"name": "Siddipet Tomato Belt", "location": "Siddipet", "lat": 18.1018, "lon": 78.8520, "crop": "Tomato", "area": 1.8, "profile": "disease"},
    {"name": "Jagtial Rice Command", "location": "Jagtial", "lat": 18.7947, "lon": 78.9164, "crop": "Rice", "area": 3.9, "profile": "balanced"},
    {"name": "Suryapet Maize Zone", "location": "Suryapet", "lat": 17.1405, "lon": 79.6196, "crop": "Maize", "area": 3.5, "profile": "balanced"},
    {"name": "Adilabad Cotton Hills", "location": "Adilabad", "lat": 19.6641, "lon": 78.5320, "crop": "Cotton", "area": 5.6, "profile": "stressed"},
    {"name": "Vikarabad Tomato Holdings", "location": "Vikarabad", "lat": 17.3385, "lon": 77.9044, "crop": "Tomato", "area": 2.1, "profile": "balanced"},
    {"name": "Kamareddy Wheat Plots", "location": "Kamareddy", "lat": 18.3210, "lon": 78.3417, "crop": "Wheat", "area": 2.8, "profile": "balanced"},
    {"name": "Rangareddy Chilli Farms", "location": "Rangareddy", "lat": 17.2543, "lon": 78.2858, "crop": "Chilli", "area": 1.6, "profile": "stressed"},
    {"name": "Peddapalli Paddy Reach", "location": "Peddapalli", "lat": 18.6132, "lon": 79.3742, "crop": "Rice", "area": 4.2, "profile": "wet"},
    {"name": "Mancherial Cotton Belt", "location": "Mancherial", "lat": 18.8728, "lon": 79.4590, "crop": "Cotton", "area": 4.7, "profile": "balanced"},
    {"name": "Hyderabad Peri-Urban Veg", "location": "Rangareddy", "lat": 17.4065, "lon": 78.4772, "crop": "Tomato", "area": 1.2, "profile": "disease"},
]

SCENARIOS = {
    "normal": {
        "label": "Normal Growing Season",
        "temp_delta": 0.0,
        "humidity_delta": 0.0,
        "rainfall_mult": 1.0,
        "moisture_delta": 0.0,
        "npk_mult": 1.0,
        "pest_delta": 0.0,
        "irrigation_delta": 0.0,
    },
    "heat": {
        "label": "Heat Stress",
        "temp_delta": 7.5,
        "humidity_delta": -12.0,
        "rainfall_mult": 0.55,
        "moisture_delta": -14.0,
        "npk_mult": 0.95,
        "pest_delta": 8.0,
        "irrigation_delta": 6.0,
    },
    "disease": {
        "label": "High Disease Risk",
        "temp_delta": 1.5,
        "humidity_delta": 18.0,
        "rainfall_mult": 1.8,
        "moisture_delta": 16.0,
        "npk_mult": 0.92,
        "pest_delta": 22.0,
        "irrigation_delta": 2.0,
    },
    "scarcity": {
        "label": "Water Scarcity",
        "temp_delta": 3.5,
        "humidity_delta": -8.0,
        "rainfall_mult": 0.25,
        "moisture_delta": -22.0,
        "npk_mult": 0.9,
        "pest_delta": 5.0,
        "irrigation_delta": -4.0,
    },
    "poor": {
        "label": "Poor Crop Conditions",
        "temp_delta": 4.0,
        "humidity_delta": 10.0,
        "rainfall_mult": 0.6,
        "moisture_delta": -12.0,
        "npk_mult": 0.62,
        "pest_delta": 28.0,
        "irrigation_delta": -2.0,
    },
}

RISK_LEVELS = ["LOW", "MODERATE", "HIGH", "CRITICAL"]
IRRIGATION_LEVELS = ["LOW", "MODERATE", "HIGH", "URGENT"]
YIELD_CATEGORIES = ["POOR", "FAIR", "GOOD", "EXCELLENT"]

DISEASE_FEATURES = [
    "crop",
    "crop_age_days",
    "temperature",
    "humidity",
    "rainfall",
    "soil_moisture",
    "soil_ph",
    "soil_nitrogen",
    "soil_phosphorus",
    "soil_potassium",
    "pest_pressure",
]

IRRIGATION_FEATURES = [
    "crop",
    "crop_age_days",
    "temperature",
    "humidity",
    "rainfall",
    "soil_moisture",
    "soil_type",
    "farm_area",
    "irrigation_amount",
    "expected_rainfall",
    "wind_speed",
    "evapotranspiration",
]

YIELD_FEATURES = [
    "crop",
    "farm_area",
    "crop_age_days",
    "temperature",
    "rainfall",
    "soil_moisture",
    "soil_ph",
    "soil_nitrogen",
    "soil_phosphorus",
    "soil_potassium",
    "disease_probability",
    "irrigation_amount",
    "previous_yield",
]


def clip(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def disease_level_from_probability(prob: float) -> str:
    if prob >= 0.75:
        return "CRITICAL"
    if prob >= 0.55:
        return "HIGH"
    if prob >= 0.32:
        return "MODERATE"
    return "LOW"


def irrigation_level_from_mm(mm: float) -> str:
    if mm >= 22:
        return "URGENT"
    if mm >= 14:
        return "HIGH"
    if mm >= 7:
        return "MODERATE"
    return "LOW"


def yield_category(crop: str, y: float) -> str:
    spec = CROPS[crop]
    span = spec["yield_max"] - spec["yield_min"]
    rel = (y - spec["yield_min"]) / max(span, 0.01)
    if rel >= 0.72:
        return "EXCELLENT"
    if rel >= 0.5:
        return "GOOD"
    if rel >= 0.3:
        return "FAIR"
    return "POOR"


def mm_to_litres(mm: float, hectares: float) -> float:
    return mm * 10_000.0 * hectares


def apply_scenario_to_row(row: dict, scenario_key: str) -> dict:
    sc = SCENARIOS.get(scenario_key, SCENARIOS["normal"])
    out = dict(row)
    out["temperature"] = clip(float(out["temperature"]) + sc["temp_delta"], 12, 48)
    out["humidity"] = clip(float(out["humidity"]) + sc["humidity_delta"], 15, 99)
    out["rainfall"] = clip(float(out["rainfall"]) * sc["rainfall_mult"], 0, 80)
    out["expected_rainfall"] = clip(float(out.get("expected_rainfall", 0)) * sc["rainfall_mult"], 0, 40)
    out["soil_moisture"] = clip(float(out["soil_moisture"]) + sc["moisture_delta"], 5, 95)
    out["soil_nitrogen"] = clip(float(out["soil_nitrogen"]) * sc["npk_mult"], 5, 140)
    out["soil_phosphorus"] = clip(float(out["soil_phosphorus"]) * sc["npk_mult"], 4, 90)
    out["soil_potassium"] = clip(float(out["soil_potassium"]) * sc["npk_mult"], 5, 120)
    out["pest_pressure"] = clip(float(out["pest_pressure"]) + sc["pest_delta"], 0, 100)
    if "irrigation_amount" in out:
        out["irrigation_amount"] = clip(float(out["irrigation_amount"]) + sc["irrigation_delta"], 0, 50)
    return out
