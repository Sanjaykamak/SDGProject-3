"""Generate a synthetic Telangana demonstration agricultural dataset."""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from ml.catalog import CROPS, DEMO_FARMS, clip, disease_level_from_probability


ROOT = Path(__file__).resolve().parents[3]
BACKEND = Path(__file__).resolve().parents[2]
OUT_PRIMARY = ROOT / "data" / "synthetic_cropguard_dataset.csv"
OUT_SECONDARY = BACKEND / "ml" / "data" / "synthetic_cropguard_dataset.csv"
META_PATH = ROOT / "data" / "dataset_metadata.json"

N_DAYS = 360
START = datetime(2025, 9, 1)


def seasonal_weather(day_of_year: int, rng: np.random.Generator, profile: str) -> dict:
    if 60 <= day_of_year <= 151:
        temp = 34.5
        humidity = 42
        rain_mean = 0.8
        wind = 3.4
    elif 152 <= day_of_year <= 273:
        temp = 29.0
        humidity = 79
        rain_mean = 7.5
        wind = 2.6
    elif 274 <= day_of_year <= 334:
        temp = 27.2
        humidity = 66
        rain_mean = 2.4
        wind = 2.2
    else:
        temp = 23.5
        humidity = 54
        rain_mean = 0.6
        wind = 2.0

    if profile == "wet":
        humidity += 8
        rain_mean *= 1.25
        temp -= 0.8
    elif profile == "dry":
        humidity -= 10
        rain_mean *= 0.45
        temp += 1.6
    elif profile == "disease":
        humidity += 12
        rain_mean *= 1.15
    elif profile == "stressed":
        temp += 2.4
        humidity -= 6
        rain_mean *= 0.7

    temp += float(rng.normal(0, 1.6))
    humidity += float(rng.normal(0, 5.5))
    rainfall = float(rng.gamma(0.55, rain_mean + 0.2)) if rain_mean > 0 else 0.0
    if rng.random() < 0.18:
        rainfall = 0.0
    wind += float(rng.normal(0, 0.6))
    return {
        "temperature": clip(temp, 14, 46),
        "humidity": clip(humidity, 18, 98),
        "rainfall": clip(rainfall, 0, 65),
        "wind_speed": clip(wind, 0.4, 8.5),
    }


def disease_probability(row: dict, spec: dict, rng: np.random.Generator) -> float:
    h = clip((row["humidity"] - 50) / 40, 0, 1)
    r = clip(row["rainfall"] / 14, 0, 1)
    sm = clip((row["soil_moisture"] - 34) / 40, 0, 1)
    t = 1 - clip(abs(row["temperature"] - 27) / 15, 0, 1)
    pest = row["pest_pressure"] / 100
    ph_stress = clip(abs(row["soil_ph"] - spec["opt_ph"]) / 2.4, 0, 1) * 0.35
    age = 0.25 + 0.5 * clip(row["crop_age_days"] / spec["growing_days"], 0, 1)
    n_imbalance = clip(abs(row["soil_nitrogen"] - spec["n_opt"]) / 50, 0, 1) * 0.2
    raw = (
        0.27 * h * spec["disease_humidity_sens"]
        + 0.15 * r
        + 0.14 * sm
        + 0.11 * t
        + 0.18 * pest
        + 0.06 * ph_stress
        + 0.05 * age
        + 0.04 * n_imbalance
    )
    raw += float(rng.normal(0, 0.075))
    return clip(raw, 0.02, 0.98)


def irrigation_required(row: dict, spec: dict, rng: np.random.Generator) -> float:
    et = spec["water_need"] * (1 + (row["temperature"] - 25) * 0.045)
    et *= 1 + row["wind_speed"] * 0.025
    et *= 1 - row["humidity"] / 220
    rain_eff = row["rainfall"] * 0.72
    expected_eff = row["expected_rainfall"] * 0.45
    deficit = max(0.0, spec["opt_moisture"] - row["soil_moisture"]) * 0.38
    recent = row["irrigation_amount"] * 0.35
    irr = et + deficit - rain_eff - expected_eff - recent
    irr += float(rng.normal(0, 1.6))
    return clip(irr, 0, 42)


def yield_t_ha(row: dict, spec: dict, rng: np.random.Generator) -> float:
    maturity = clip(row["crop_age_days"] / spec["growing_days"], 0, 1.05)
    age_f = 0.42 + 0.58 * min(maturity, 1.0)
    m_dev = abs(row["soil_moisture"] - spec["opt_moisture"]) / 42
    moisture_f = clip(1 - m_dev, 0.38, 1.12)
    t_dev = abs(row["temperature"] - spec["opt_temp"]) / 18
    temp_f = clip(1 - t_dev, 0.48, 1.1)
    n_f = clip(row["soil_nitrogen"] / spec["n_opt"], 0.45, 1.18)
    p_f = clip(row["soil_phosphorus"] / spec["p_opt"], 0.45, 1.12)
    k_f = clip(row["soil_potassium"] / spec["k_opt"], 0.45, 1.12)
    nut_f = (n_f + p_f + k_f) / 3
    dis_f = 1 - row["disease_probability"] * 0.48
    irr_opt = spec["water_need"] * 1.15
    irr_dev = abs(row["irrigation_amount"] - irr_opt) / 22
    irr_f = clip(1 - irr_dev * 0.55, 0.58, 1.12)
    ph_f = clip(1 - abs(row["soil_ph"] - spec["opt_ph"]) / 3.0, 0.58, 1.06)
    y = spec["yield_base"] * age_f * moisture_f * temp_f * nut_f * dis_f * irr_f * ph_f
    y *= float(rng.uniform(0.82, 1.18))
    y += float(rng.normal(0, spec["yield_base"] * 0.07))
    return clip(y, spec["yield_min"] * 0.85, spec["yield_max"] * 1.05)


def health_from_row(row: dict) -> tuple[float, str]:
    score = (
        100
        - row["disease_probability"] * 45
        - max(0, 35 - row["soil_moisture"]) * 0.7
        - max(0, row["soil_moisture"] - 78) * 0.5
        - row["pest_pressure"] * 0.18
        - abs(row["soil_ph"] - 6.5) * 4
    )
    score = clip(score + (row["soil_nitrogen"] - 30) * 0.08, 18, 97)
    if score >= 78:
        status = "HEALTHY"
    elif score >= 62:
        status = "WATCH"
    elif score >= 45:
        status = "STRESSED"
    else:
        status = "CRITICAL"
    return score, status


def generate(n_days: int = N_DAYS, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows: list[dict] = []
    for farm_id, farm in enumerate(DEMO_FARMS, start=1):
        crop = farm["crop"]
        spec = CROPS[crop]
        soil_type = spec["soil_types"][farm_id % len(spec["soil_types"])]
        n_base = spec["n_opt"] + float(rng.normal(0, 8))
        p_base = spec["p_opt"] + float(rng.normal(0, 5))
        k_base = spec["k_opt"] + float(rng.normal(0, 6))
        moisture_base = spec["opt_moisture"] + float(rng.normal(0, 6))
        if farm["profile"] == "dry":
            moisture_base -= 10
            n_base -= 6
        elif farm["profile"] == "wet":
            moisture_base += 8
        elif farm["profile"] == "stressed":
            n_base -= 18
            p_base -= 10
            k_base -= 12
            moisture_base -= 8
        elif farm["profile"] == "disease":
            moisture_base += 7

        previous_yield = spec["yield_base"] * float(rng.uniform(0.82, 1.08))
        planting_offset = int(rng.integers(0, 40))

        for d in range(n_days):
            ts = START + timedelta(days=d)
            doy = int(ts.timetuple().tm_yday)
            w = seasonal_weather(doy, rng, farm["profile"])
            crop_age = (d + planting_offset) % spec["growing_days"] + 12
            soil_moisture = clip(
                moisture_base + (w["rainfall"] * 1.1) - (w["temperature"] - 26) * 0.7 + float(rng.normal(0, 3.2)),
                8,
                92,
            )
            soil_ph = clip(spec["opt_ph"] + float(rng.normal(0, 0.35)), 4.8, 8.6)
            nitrogen = clip(n_base + float(rng.normal(0, 4.5)) - d * 0.01, 8, 130)
            phosphorus = clip(p_base + float(rng.normal(0, 3.0)), 5, 85)
            potassium = clip(k_base + float(rng.normal(0, 3.5)), 6, 110)
            pest = clip(
                18
                + (10 if farm["profile"] in {"disease", "stressed"} else 0)
                + (w["humidity"] - 60) * 0.35
                + float(rng.normal(0, 8)),
                2,
                96,
            )
            recent_irr = clip(
                spec["water_need"] * 0.9
                + (spec["opt_moisture"] - soil_moisture) * 0.2
                + float(rng.normal(0, 3)),
                0,
                40,
            )
            expected_rain = clip(w["rainfall"] * float(rng.uniform(0.3, 1.1)) + float(rng.normal(0, 1.2)), 0, 28)
            et = clip(w["temperature"] * 0.18 + w["wind_speed"] * 0.35 - w["humidity"] * 0.02, 1, 18)

            row = {
                "timestamp": ts.isoformat(timespec="seconds"),
                "farm_id": farm_id,
                "farm_name": farm["name"],
                "location": farm["location"],
                "crop": crop,
                "crop_age_days": int(crop_age),
                "farm_area": farm["area"],
                "temperature": round(w["temperature"], 2),
                "humidity": round(w["humidity"], 2),
                "rainfall": round(w["rainfall"], 2),
                "wind_speed": round(w["wind_speed"], 2),
                "soil_moisture": round(soil_moisture, 2),
                "soil_ph": round(soil_ph, 2),
                "soil_nitrogen": round(nitrogen, 2),
                "soil_phosphorus": round(phosphorus, 2),
                "soil_potassium": round(potassium, 2),
                "soil_type": soil_type,
                "irrigation_amount": round(recent_irr, 2),
                "irrigation_frequency": int(clip(3 + (spec["opt_moisture"] - soil_moisture) / 12, 1, 7)),
                "pest_pressure": round(pest, 2),
                "previous_yield": round(previous_yield, 3),
                "expected_rainfall": round(expected_rain, 2),
                "evapotranspiration": round(et, 2),
            }
            row["disease_probability"] = round(disease_probability(row, spec, rng), 4)
            row["disease_risk"] = disease_level_from_probability(row["disease_probability"])
            row["irrigation_required_mm"] = round(irrigation_required(row, spec, rng), 2)
            row["yield_tons_per_hectare"] = round(yield_t_ha(row, spec, rng), 3)
            health_score, health_status = health_from_row(row)
            row["crop_health"] = round(health_score, 2)
            row["crop_health_status"] = health_status
            rows.append(row)

    df = pd.DataFrame(rows)
    return df


def save(df: pd.DataFrame) -> None:
    OUT_PRIMARY.parent.mkdir(parents=True, exist_ok=True)
    OUT_SECONDARY.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_PRIMARY, index=False)
    df.to_csv(OUT_SECONDARY, index=False)
    meta = {
        "name": "AI CropGuard Synthetic Demonstration Dataset",
        "label": "SYNTHETIC DEMONSTRATION DATA",
        "records": int(len(df)),
        "columns": int(df.shape[1]),
        "farms": int(df["farm_id"].nunique()),
        "crops": sorted(df["crop"].unique().tolist()),
        "locations": sorted(df["location"].unique().tolist()),
        "date_start": str(df["timestamp"].min()),
        "date_end": str(df["timestamp"].max()),
        "missing_values": int(df.isna().sum().sum()),
        "disclaimer": (
            "Synthetic demonstration data generated for academic/research use. "
            "Not government, survey, sensor, or farm-reported data."
        ),
        "generated_at": datetime.utcnow().isoformat(timespec="seconds") + "Z",
    }
    META_PATH.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"Wrote {len(df)} records to {OUT_PRIMARY}")
    print(f"Copy: {OUT_SECONDARY}")
    print(f"Metadata: {META_PATH}")


if __name__ == "__main__":
    frame = generate()
    save(frame)
