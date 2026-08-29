from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.database.models import AppState
from app.services.snapshot import build_farm_snapshots, persist_scenario_outputs
from ml.catalog import SCENARIOS


def get_scenario(db: Session) -> str:
    state = db.query(AppState).filter(AppState.id == 1).first()
    if not state:
        state = AppState(id=1, scenario="normal", updated_at=datetime.now(timezone.utc))
        db.add(state)
        db.commit()
    return state.scenario


def set_scenario(db: Session, scenario: str) -> str:
    if scenario not in SCENARIOS:
        raise ValueError("Unknown scenario")
    state = db.query(AppState).filter(AppState.id == 1).first()
    if not state:
        state = AppState(id=1, scenario=scenario, updated_at=datetime.now(timezone.utc))
        db.add(state)
    else:
        state.scenario = scenario
        state.updated_at = datetime.now(timezone.utc)
    db.commit()
    snaps = build_farm_snapshots(db, scenario)
    persist_scenario_outputs(db, snaps, scenario)
    return scenario


def scenario_payload(db: Session) -> dict:
    key = get_scenario(db)
    info = SCENARIOS[key]
    return {
        "scenario": key,
        "label": info["label"],
        "options": [{"id": k, "label": v["label"]} for k, v in SCENARIOS.items()],
    }
