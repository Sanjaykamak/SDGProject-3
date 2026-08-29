from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.database.models import Alert, Farm, Recommendation


def rebuild_alerts_and_recommendations(db: Session, snapshots: list[dict], scenario: str) -> None:
    db.query(Alert).filter(Alert.scenario == scenario).delete()
    db.query(Recommendation).filter(Recommendation.scenario == scenario).delete()
    db.commit()

    farms = {f.id: f for f in db.query(Farm).all()}
    now = datetime.now(timezone.utc)

    for snap in snapshots:
        farm = farms.get(snap["farm_id"])
        if not farm:
            continue
        loc = farm.location
        crop = snap["crop"]
        risk = snap["disease_risk"]
        irr_level = snap["irrigation_level"]
        health = snap["health_status"]
        ycat = snap["yield_category"]
        moisture = snap["soil_moisture"]
        humidity = snap["humidity"]
        mm = snap["irrigation_mm"]

        if risk in {"HIGH", "CRITICAL"}:
            db.add(
                Alert(
                    farm_id=farm.id,
                    timestamp=now,
                    alert_type="DISEASE RISK",
                    severity=risk,
                    title=f"{risk} disease risk — {loc}",
                    message=(
                        f"{farm.name} ({crop}) has an estimated disease probability of "
                        f"{snap['disease_probability']*100:.0f}%."
                    ),
                    factors=f"Humidity {humidity:.0f}%; rainfall {snap['rainfall']:.1f} mm; soil moisture {moisture:.0f}%",
                    recommended_action="Inspect crop health and consider professional agricultural assessment.",
                    scenario=scenario,
                )
            )
            db.add(
                Recommendation(
                    farm_id=farm.id,
                    timestamp=now,
                    category="DISEASE",
                    title=f"Scout {crop} at {loc}",
                    message="Inspect this crop for visible signs of disease. Estimated risk is elevated; this is not a diagnosis.",
                    priority=1 if risk == "CRITICAL" else 2,
                    scenario=scenario,
                )
            )
        if irr_level in {"HIGH", "URGENT"} or moisture < 28:
            db.add(
                Alert(
                    farm_id=farm.id,
                    timestamp=now,
                    alert_type="WATER STRESS" if moisture < 28 else "HIGH WATER REQUIREMENT",
                    severity="HIGH" if irr_level == "URGENT" or moisture < 22 else "MODERATE",
                    title=f"{'Urgent irrigation' if irr_level == 'URGENT' else 'Elevated irrigation need'} — {loc}",
                    message=(
                        f"Estimated irrigation requirement is {mm:.1f} mm "
                        f"({snap['water_litres']:,.0f} litres) for {farm.farm_area_hectares:.1f} ha."
                    ),
                    factors=f"Soil moisture {moisture:.0f}%; temperature {snap['temperature']:.1f}°C",
                    recommended_action="Prioritize irrigation because soil moisture is below the estimated requirement.",
                    scenario=scenario,
                )
            )
            db.add(
                Recommendation(
                    farm_id=farm.id,
                    timestamp=now,
                    category="IRRIGATION",
                    title=f"Prioritize irrigation at {loc}",
                    message=(
                        f"Prioritize irrigation because soil moisture ({moisture:.0f}%) is below the estimated requirement. "
                        f"Model estimate: {mm:.1f} mm."
                    ),
                    priority=1 if irr_level == "URGENT" else 2,
                    scenario=scenario,
                )
            )
        elif moisture > 72 and mm < 8:
            db.add(
                Recommendation(
                    farm_id=farm.id,
                    timestamp=now,
                    category="WATER EFFICIENCY",
                    title=f"Reduce unnecessary irrigation at {loc}",
                    message=(
                        "Reduce irrigation because soil moisture is already elevated. "
                        "Review irrigation scheduling to reduce unnecessary water use."
                    ),
                    priority=3,
                    scenario=scenario,
                )
            )
            db.add(
                Alert(
                    farm_id=farm.id,
                    timestamp=now,
                    alert_type="INFO",
                    severity="INFO",
                    title=f"High soil moisture — {loc}",
                    message="Soil moisture is elevated; additional irrigation may be unnecessary.",
                    factors=f"Soil moisture {moisture:.0f}%",
                    recommended_action="Review irrigation scheduling to reduce unnecessary water use.",
                    scenario=scenario,
                )
            )
        if health in {"STRESSED", "CRITICAL"}:
            db.add(
                Alert(
                    farm_id=farm.id,
                    timestamp=now,
                    alert_type="LOW CROP HEALTH",
                    severity="HIGH" if health == "CRITICAL" else "MODERATE",
                    title=f"{health.title()} crop health — {loc}",
                    message=f"{crop} health score is {snap['health_score']:.0f} at {farm.name}.",
                    factors=f"Disease {risk}; moisture {moisture:.0f}%",
                    recommended_action="Walk the field and review water, nutrients and pest pressure together.",
                    scenario=scenario,
                )
            )
        if ycat in {"POOR", "FAIR"}:
            db.add(
                Alert(
                    farm_id=farm.id,
                    timestamp=now,
                    alert_type="LOW EXPECTED YIELD",
                    severity="HIGH" if ycat == "POOR" else "MODERATE",
                    title=f"{ycat.title()} expected yield — {loc}",
                    message=f"Predicted yield is {snap['yield_t_ha']:.2f} t/ha ({ycat}).",
                    factors=f"Disease {risk}; N {snap['soil_nitrogen']:.0f}",
                    recommended_action="Consider soil nutrient testing because nutrient or stress factors may be limiting expected yield.",
                    scenario=scenario,
                )
            )
            db.add(
                Recommendation(
                    farm_id=farm.id,
                    timestamp=now,
                    category="YIELD",
                    title=f"Yield risk at {loc}",
                    message=(
                        "Consider soil nutrient testing because nutrient levels may be limiting expected yield. "
                        "Also review disease-risk and moisture constraints."
                    ),
                    priority=2,
                    scenario=scenario,
                )
            )
        if risk == "CRITICAL" and (irr_level == "URGENT" or health == "CRITICAL"):
            db.add(
                Alert(
                    farm_id=farm.id,
                    timestamp=now,
                    alert_type="CRITICAL CROP RISK",
                    severity="CRITICAL",
                    title=f"Critical combined risk — {loc}",
                    message="Estimated disease risk and water/health stress are simultaneously elevated.",
                    factors=f"{risk} disease; {irr_level} irrigation; {health} health",
                    recommended_action="Treat this farm as a priority for inspection and professional assessment.",
                    scenario=scenario,
                )
            )
        if snap.get("potential_saving_mm", 0) > 4:
            db.add(
                Recommendation(
                    farm_id=farm.id,
                    timestamp=now,
                    category="WATER EFFICIENCY",
                    title=f"Possible water-use reduction at {loc}",
                    message=(
                        f"Estimated potential water saving of {snap['potential_saving_mm']:.1f} mm "
                        f"({snap['potential_saving_litres']:,.0f} litres) if irrigation is aligned to the model estimate. "
                        "This is not a guarantee of water saved."
                    ),
                    priority=3,
                    scenario=scenario,
                )
            )

    db.commit()
