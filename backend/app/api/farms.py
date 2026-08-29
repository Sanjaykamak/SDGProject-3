from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.models import Crop, Farm
from app.database.session import get_db
from app.services.scenario import get_scenario
from app.services.snapshot import build_farm_snapshots

router = APIRouter(tags=["farms"])


@router.get("/api/farms")
def list_farms(db: Session = Depends(get_db)):
    farms = db.query(Farm).all()
    return [
        {
            "id": f.id,
            "name": f.name,
            "location": f.location,
            "district": f.district,
            "state": f.state,
            "country": f.country,
            "latitude": f.latitude,
            "longitude": f.longitude,
            "crop_id": f.crop_id,
            "crop_name": f.crop.name if f.crop else None,
            "farm_area_hectares": f.farm_area_hectares,
            "soil_type": f.soil_type,
            "bias_profile": f.bias_profile,
        }
        for f in farms
    ]


@router.get("/api/crops")
def list_crops(db: Session = Depends(get_db)):
    crops = db.query(Crop).all()
    return [
        {
            "id": c.id,
            "name": c.name,
            "typical_yield_min": c.typical_yield_min,
            "typical_yield_max": c.typical_yield_max,
            "water_need_mm": c.water_need_mm,
            "growing_days": c.growing_days,
            "opt_temp": c.opt_temp,
            "opt_moisture": c.opt_moisture,
            "opt_ph": c.opt_ph,
        }
        for c in crops
    ]


@router.get("/api/crop-health")
def crop_health(
    crop: str | None = Query(default=None),
    location: str | None = Query(default=None),
    risk: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    scenario = get_scenario(db)
    snaps = build_farm_snapshots(db, scenario)
    rows = []
    for s in snaps:
        if crop and s["crop"].lower() != crop.lower():
            continue
        if location and location.lower() not in s["location"].lower():
            continue
        if risk and s["disease_risk"].upper() != risk.upper():
            continue
        rows.append(
            {
                "farm_id": s["farm_id"],
                "farm": s["farm_name"],
                "crop": s["crop"],
                "location": s["location"],
                "age": s["crop_age_days"],
                "disease_risk": s["disease_risk"],
                "disease_probability": s["disease_probability"],
                "soil_moisture": s["soil_moisture"],
                "temperature": s["temperature"],
                "humidity": s["humidity"],
                "expected_yield": s["yield_t_ha"],
                "health_status": s["health_status"],
                "health_score": s["health_score"],
                "status": s["status"],
            }
        )
    return {"scenario": scenario, "count": len(rows), "items": rows}


@router.get("/api/map")
def map_data(db: Session = Depends(get_db)):
    scenario = get_scenario(db)
    snaps = build_farm_snapshots(db, scenario)
    return {
        "scenario": scenario,
        "center": {"lat": 18.0, "lon": 79.0},
        "farms": [
            {
                "farm_id": s["farm_id"],
                "name": s["farm_name"],
                "location": s["location"],
                "crop": s["crop"],
                "area": s["farm_area_hectares"],
                "latitude": s["latitude"],
                "longitude": s["longitude"],
                "health_status": s["health_status"],
                "health_score": s["health_score"],
                "disease_risk": s["disease_risk"],
                "disease_probability": s["disease_probability"],
                "irrigation_level": s["irrigation_level"],
                "irrigation_mm": s["irrigation_mm"],
                "soil_moisture": s["soil_moisture"],
                "expected_yield": s["yield_t_ha"],
                "status": s["status"],
            }
            for s in snaps
        ],
    }
