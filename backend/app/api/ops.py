from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.models import Alert, Farm, Recommendation
from app.database.session import get_db
from app.schemas.predictions import AlertCreateIn, ScenarioIn
from app.services.scenario import get_scenario, scenario_payload, set_scenario

router = APIRouter(tags=["ops"])


@router.get("/api/scenario")
def get_current_scenario(db: Session = Depends(get_db)):
    return scenario_payload(db)


@router.post("/api/scenario")
def change_scenario(body: ScenarioIn, db: Session = Depends(get_db)):
    key = set_scenario(db, body.scenario)
    return scenario_payload(db) | {"applied": key}


@router.get("/api/alerts")
def list_alerts(
    acknowledged: bool | None = Query(default=None),
    db: Session = Depends(get_db),
):
    scenario = get_scenario(db)
    q = db.query(Alert).filter(Alert.scenario == scenario).order_by(Alert.timestamp.desc())
    if acknowledged is not None:
        q = q.filter(Alert.acknowledged.is_(acknowledged))
    farms = {f.id: f for f in db.query(Farm).all()}
    items = []
    for a in q.all():
        farm = farms.get(a.farm_id) if a.farm_id else None
        items.append(
            {
                "id": a.id,
                "farm_id": a.farm_id,
                "farm_name": farm.name if farm else None,
                "location": farm.location if farm else None,
                "timestamp": a.timestamp,
                "alert_type": a.alert_type,
                "severity": a.severity,
                "title": a.title,
                "message": a.message,
                "factors": a.factors,
                "recommended_action": a.recommended_action,
                "acknowledged": a.acknowledged,
                "scenario": a.scenario,
            }
        )
    return {"scenario": scenario, "count": len(items), "items": items}


@router.post("/api/alerts")
def create_alert(body: AlertCreateIn, db: Session = Depends(get_db)):
    scenario = get_scenario(db)
    alert = Alert(
        farm_id=body.farm_id,
        alert_type=body.alert_type,
        severity=body.severity,
        title=body.title,
        message=body.message,
        factors=body.factors,
        recommended_action=body.recommended_action,
        scenario=scenario,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return {"id": alert.id, "status": "created"}


@router.post("/api/alerts/{alert_id}/acknowledge")
def acknowledge_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found.")
    alert.acknowledged = True
    db.commit()
    return {"id": alert.id, "acknowledged": True}


@router.get("/api/recommendations")
def list_recommendations(db: Session = Depends(get_db)):
    scenario = get_scenario(db)
    recs = (
        db.query(Recommendation)
        .filter(Recommendation.scenario == scenario)
        .order_by(Recommendation.priority.asc(), Recommendation.timestamp.desc())
        .all()
    )
    farms = {f.id: f for f in db.query(Farm).all()}
    items = []
    for r in recs:
        farm = farms.get(r.farm_id) if r.farm_id else None
        items.append(
            {
                "id": r.id,
                "farm_id": r.farm_id,
                "farm_name": farm.name if farm else None,
                "location": farm.location if farm else None,
                "timestamp": r.timestamp,
                "category": r.category,
                "title": r.title,
                "message": r.message,
                "priority": r.priority,
                "scenario": r.scenario,
            }
        )
    return {"scenario": scenario, "count": len(items), "items": items}
