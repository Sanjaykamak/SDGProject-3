from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.predictions import (
    DiseasePredictIn,
    IrrigationPredictIn,
    YieldPredictIn,
)
from app.services.prediction import predict_disease, predict_irrigation, predict_yield
from app.services.scenario import get_scenario

router = APIRouter(tags=["predictions"])


@router.post("/api/predict-disease")
def api_predict_disease(body: DiseasePredictIn, db: Session = Depends(get_db)):
    scenario = get_scenario(db)
    return predict_disease(db, body.model_dump(), scenario=scenario, persist=True)


@router.post("/api/predict-irrigation")
def api_predict_irrigation(body: IrrigationPredictIn, db: Session = Depends(get_db)):
    scenario = get_scenario(db)
    return predict_irrigation(db, body.model_dump(), scenario=scenario, persist=True)


@router.post("/api/predict-yield")
def api_predict_yield(body: YieldPredictIn, db: Session = Depends(get_db)):
    scenario = get_scenario(db)
    return predict_yield(db, body.model_dump(), scenario=scenario, persist=True)
