from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.analytics.dashboard import dashboard_payload
from app.database.session import get_db

router = APIRouter(tags=["dashboard"])


@router.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db)):
    return dashboard_payload(db)
