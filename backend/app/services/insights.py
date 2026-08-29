from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.database.models import (
    CropHealth,
    Farm,
    SoilReading,
    WeatherReading,
)
from app.services.snapshot import build_farm_snapshots
from ml.catalog import apply_scenario_to_row


def compute_insights(db: Session, snaps: list[dict], scenario: str) -> list[str]:
    if not snaps:
        return ["No farm snapshots are available yet."]
    insights: list[str] = []
    high_disease = [s for s in snaps if s["disease_risk"] in {"HIGH", "CRITICAL"}]
    if high_disease:
        insights.append(
            f"{len(high_disease)} farm{'s' if len(high_disease) != 1 else ''} currently show elevated estimated disease risk."
        )
    by_crop: dict[str, list[float]] = defaultdict(list)
    for s in snaps:
        by_crop[s["crop"]].append(s["disease_probability"])
    if by_crop:
        worst = max(by_crop.items(), key=lambda kv: sum(kv[1]) / len(kv[1]))
        insights.append(
            f"{worst[0]} farms currently have the highest estimated disease risk "
            f"(average probability {sum(worst[1])/len(worst[1])*100:.0f}%)."
        )
    dry = [s for s in snaps if s["soil_moisture"] < 30]
    if dry:
        insights.append(
            f"{len(dry)} farm{'s' if len(dry) != 1 else ''} show low soil moisture and may require irrigation."
        )
    water = [s for s in snaps if s["irrigation_level"] in {"HIGH", "URGENT"}]
    if water:
        insights.append(
            f"Estimated irrigation demand is elevated on {len(water)} farm{'s' if len(water) != 1 else ''}."
        )

    week_change = _irrigation_week_change(db, scenario)
    if week_change is not None:
        direction = "higher" if week_change >= 0 else "lower"
        insights.append(
            f"Estimated water demand is approximately {abs(week_change)*100:.0f}% {direction} than the previous week."
        )

    low_yield = [s for s in snaps if s["yield_category"] in {"POOR", "FAIR"}]
    if low_yield:
        insights.append(
            f"Expected yield is lower on {len(low_yield)} farm{'s' if len(low_yield) != 1 else ''} experiencing water, nutrient or disease stress."
        )
    savings = sum(s.get("potential_saving_litres", 0) for s in snaps)
    if savings > 1000:
        insights.append(
            f"Estimated potential water saving across monitored farms is about {savings/1000:,.0f} thousand litres if irrigation is aligned to model estimates."
        )
    statuses = Counter(s["status"] for s in snaps)
    if statuses.get("CRITICAL"):
        insights.append(f"{statuses['CRITICAL']} farm(s) currently require urgent attention.")
    return insights[:6]


def _irrigation_week_change(db: Session, scenario: str) -> float | None:
    latest = db.query(WeatherReading.timestamp).order_by(WeatherReading.timestamp.desc()).first()
    if not latest:
        return None
    end = latest[0]
    mid = end - timedelta(days=7)
    start = end - timedelta(days=14)

    def avg_rain(a, b):
        rows = (
            db.query(WeatherReading)
            .filter(WeatherReading.timestamp >= a, WeatherReading.timestamp < b)
            .all()
        )
        if not rows:
            return None
        return sum(r.rainfall for r in rows) / len(rows)

    prev = avg_rain(start, mid)
    curr = avg_rain(mid, end)
    if prev is None or curr is None or prev == 0:
        return None
    # Inverse of rainfall as a rough water-demand proxy
    prev_demand = 1 / (1 + prev)
    curr_demand = 1 / (1 + curr)
    if scenario in {"heat", "scarcity", "poor"}:
        curr_demand *= 1.18
    return (curr_demand - prev_demand) / prev_demand
