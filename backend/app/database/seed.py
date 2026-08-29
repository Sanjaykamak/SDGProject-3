from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
from sqlalchemy.orm import Session

from app.config.settings import PROJECT_DATA_DIR
from app.database.models import (
    AppState,
    Crop,
    CropHealth,
    Farm,
    HistoricalEvent,
    SoilReading,
    User,
    WeatherReading,
)
from app.services.snapshot import build_farm_snapshots, persist_scenario_outputs
from ml.catalog import CROPS, DEMO_FARMS


def seed_if_empty(db: Session) -> None:
    if db.query(Farm).count() > 0:
        return
    seed_database(db)


def seed_database(db: Session) -> None:
    csv_path = PROJECT_DATA_DIR / "synthetic_cropguard_dataset.csv"
    if not csv_path.exists():
        from ml.training.generate_dataset import generate, save

        save(generate())

    crop_map: dict[str, Crop] = {}
    for name, spec in CROPS.items():
        crop = Crop(
            name=name,
            typical_yield_min=spec["yield_min"],
            typical_yield_max=spec["yield_max"],
            water_need_mm=spec["water_need"],
            disease_humidity_sensitivity=spec["disease_humidity_sens"],
            growing_days=spec["growing_days"],
            opt_temp=spec["opt_temp"],
            opt_moisture=spec["opt_moisture"],
            opt_ph=spec["opt_ph"],
        )
        db.add(crop)
        db.flush()
        crop_map[name] = crop

    farm_map: dict[int, Farm] = {}
    for i, spec in enumerate(DEMO_FARMS, start=1):
        crop = crop_map[spec["crop"]]
        soil_type = CROPS[spec["crop"]]["soil_types"][i % len(CROPS[spec["crop"]]["soil_types"])]
        farm = Farm(
            name=spec["name"],
            location=spec["location"],
            district=spec["location"],
            state="Telangana",
            country="India",
            latitude=spec["lat"] + (i % 3) * 0.012,
            longitude=spec["lon"] + (i % 4) * 0.01,
            crop_id=crop.id,
            farm_area_hectares=spec["area"],
            soil_type=soil_type,
            bias_profile=spec["profile"],
        )
        db.add(farm)
        db.flush()
        farm_map[i] = farm

    db.add_all(
        [
            User(username="operator", display_name="CropGuard Operator", role="operator"),
            User(username="agronomist", display_name="Demo Agronomist", role="advisor"),
        ]
    )
    db.add(AppState(id=1, scenario="normal", updated_at=datetime.utcnow()))
    db.commit()

    df = pd.read_csv(csv_path, parse_dates=["timestamp"])
    soils: list[SoilReading] = []
    weathers: list[WeatherReading] = []
    healths: list[CropHealth] = []
    events: list[HistoricalEvent] = []

    for rec in df.itertuples(index=False):
        farm = farm_map.get(int(rec.farm_id))
        if not farm:
            continue
        ts = rec.timestamp.to_pydatetime() if hasattr(rec.timestamp, "to_pydatetime") else rec.timestamp
        soils.append(
            SoilReading(
                farm_id=farm.id,
                timestamp=ts,
                soil_moisture=float(rec.soil_moisture),
                soil_ph=float(rec.soil_ph),
                soil_nitrogen=float(rec.soil_nitrogen),
                soil_phosphorus=float(rec.soil_phosphorus),
                soil_potassium=float(rec.soil_potassium),
                soil_type=str(rec.soil_type),
                source="DEMO",
            )
        )
        weathers.append(
            WeatherReading(
                farm_id=farm.id,
                timestamp=ts,
                temperature=float(rec.temperature),
                humidity=float(rec.humidity),
                rainfall=float(rec.rainfall),
                wind_speed=float(rec.wind_speed),
                expected_rainfall=float(rec.expected_rainfall),
                source="DEMO",
            )
        )
        healths.append(
            CropHealth(
                farm_id=farm.id,
                timestamp=ts,
                crop_age_days=int(rec.crop_age_days),
                health_score=float(rec.crop_health),
                health_status=str(rec.crop_health_status),
                pest_pressure=float(rec.pest_pressure),
                irrigation_amount=float(rec.irrigation_amount),
                previous_yield=float(rec.previous_yield),
                source="DEMO",
                scenario="normal",
            )
        )
        if int(rec.farm_id) % 5 == 0 and rec.disease_risk in {"HIGH", "CRITICAL"} and rec.humidity > 80:
            events.append(
                HistoricalEvent(
                    farm_id=farm.id,
                    timestamp=ts,
                    event_type="DISEASE_RISK",
                    description=f"Elevated estimated disease risk ({rec.disease_risk}) at {farm.location}.",
                    values_json="{}",
                    scenario="normal",
                )
            )

    db.bulk_save_objects(soils)
    db.bulk_save_objects(weathers)
    db.bulk_save_objects(healths)
    if events:
        db.bulk_save_objects(events[:400])
    db.commit()

    snaps = build_farm_snapshots(db, "normal")
    persist_scenario_outputs(db, snaps, "normal")
