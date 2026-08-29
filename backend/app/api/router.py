from fastapi import APIRouter

from app.api import dashboard, farms, health, history, ops, predict


def register_routes(app) -> None:
    app.include_router(health.router)
    app.include_router(dashboard.router)
    app.include_router(farms.router)
    app.include_router(predict.router)
    app.include_router(ops.router)
    app.include_router(history.router)
