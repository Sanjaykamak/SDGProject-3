from __future__ import annotations

from collections import Counter, defaultdict
from datetime import timedelta

from sqlalchemy.orm import Session

from app.database.models import CropHealth, Farm, SoilReading, WeatherReading
from app.services.insights import compute_insights
from app.services.snapshot import build_farm_snapshots
from app.services.scenario import get_scenario


def dashboard_payload(db: Session) -> dict:
    scenario = get_scenario(db)
    snaps = build_farm_snapshots(db, scenario)
    farms = db.query(Farm).count()
    area = sum(s["farm_area_hectares"] for s in snaps)
    avg_health = sum(s["health_score"] for s in snaps) / len(snaps) if snaps else 0
    high_disease = sum(1 for s in snaps if s["disease_risk"] in {"HIGH", "CRITICAL"})
    total_yield = sum(s["total_production_t"] for s in snaps)
    avg_irr = sum(s["irrigation_mm"] for s in snaps) / len(snaps) if snaps else 0
    water = sum(s["water_litres"] for s in snaps)
    attention = [s for s in snaps if s["status"] in {"ATTENTION", "CRITICAL"}]
    from app.database.models import Alert

    active_alerts = (
        db.query(Alert).filter(Alert.scenario == scenario, Alert.acknowledged.is_(False)).count()
    )

    health_dist = Counter(s["health_status"] for s in snaps)
    risk_dist = Counter(s["disease_risk"] for s in snaps)

    yield_compare = []
    for s in snaps:
        yield_compare.append(
            {
                "farm": s["farm_name"],
                "crop": s["crop"],
                "predicted": s["yield_t_ha"],
                "previous": s.get("previous_yield", 0),
            }
        )

    crop_yield = defaultdict(list)
    for s in snaps:
        crop_yield[s["crop"]].append(s["yield_t_ha"])
    crop_yield_avg = [{"crop": k, "yield_t_ha": sum(v) / len(v)} for k, v in crop_yield.items()]

    area_health = [{"location": s["location"], "health": s["health_score"], "crop": s["crop"]} for s in snaps]

    trends = _history_trends(db, scenario)

    table = [
        {
            "farm_id": s["farm_id"],
            "farm": s["farm_name"],
            "location": s["location"],
            "crop": s["crop"],
            "health": s["health_status"],
            "health_score": s["health_score"],
            "disease_risk": s["disease_risk"],
            "irrigation": s["irrigation_level"],
            "irrigation_mm": s["irrigation_mm"],
            "expected_yield": s["yield_t_ha"],
            "status": s["status"],
        }
        for s in snaps
    ]

    return {
        "scenario": scenario,
        "dataset_label": "SYNTHETIC DEMONSTRATION DATA",
        "kpis": {
            "total_farms": farms,
            "total_area_ha": round(area, 2),
            "average_crop_health": round(avg_health, 1),
            "high_disease_risk_farms": high_disease,
            "total_predicted_yield_t": round(total_yield, 2),
            "average_irrigation_mm": round(avg_irr, 2),
            "water_usage_litres": round(water, 0),
            "active_alerts": active_alerts,
            "areas_requiring_attention": len(attention),
        },
        "charts": {
            "crop_health_distribution": [{"name": k, "value": v} for k, v in health_dist.items()],
            "disease_risk_distribution": [{"name": k, "value": v} for k, v in risk_dist.items()],
            "actual_vs_predicted_yield": yield_compare,
            "crop_wise_yield": crop_yield_avg,
            "area_wise_crop_health": area_health,
            "irrigation_trend": trends["irrigation"],
            "rainfall_trend": trends["rainfall"],
            "soil_moisture_trend": trends["moisture"],
        },
        "farms": table,
        "insights": compute_insights(db, snaps, scenario),
        "attention": [
            {
                "farm": s["farm_name"],
                "location": s["location"],
                "status": s["status"],
                "reason": s["disease_risk"] + " disease, " + s["irrigation_level"] + " irrigation",
            }
            for s in attention
        ],
    }


def _history_trends(db: Session, scenario: str) -> dict:
    latest = db.query(WeatherReading.timestamp).order_by(WeatherReading.timestamp.desc()).first()
    if not latest:
        return {"irrigation": [], "rainfall": [], "moisture": []}
    end = latest[0]
    start = end - timedelta(days=30)
    weather = (
        db.query(WeatherReading)
        .filter(WeatherReading.timestamp >= start)
        .order_by(WeatherReading.timestamp.asc())
        .all()
    )
    soil = (
        db.query(SoilReading)
        .filter(SoilReading.timestamp >= start)
        .order_by(SoilReading.timestamp.asc())
        .all()
    )
    health = (
        db.query(CropHealth)
        .filter(CropHealth.timestamp >= start)
        .order_by(CropHealth.timestamp.asc())
        .all()
    )

    def daily_avg(rows, attr):
        buckets: dict[str, list[float]] = defaultdict(list)
        for r in rows:
            key = r.timestamp.date().isoformat()
            buckets[key].append(float(getattr(r, attr)))
        out = [{"date": k, "value": sum(v) / len(v)} for k, v in sorted(buckets.items())]
        if scenario != "normal":
            from ml.catalog import SCENARIOS

            sc = SCENARIOS[scenario]
            if attr == "rainfall":
                for row in out[-14:]:
                    row["value"] *= sc["rainfall_mult"]
            if attr == "soil_moisture":
                for row in out[-14:]:
                    row["value"] = max(5, min(95, row["value"] + sc["moisture_delta"]))
            if attr == "irrigation_amount":
                for row in out[-14:]:
                    row["value"] = max(0, row["value"] + sc["irrigation_delta"])
        return out

    return {
        "irrigation": daily_avg(health, "irrigation_amount"),
        "rainfall": daily_avg(weather, "rainfall"),
        "moisture": daily_avg(soil, "soil_moisture"),
    }
