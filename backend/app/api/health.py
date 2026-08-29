from datetime import datetime

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/api/health")
def health():
    return {
        "status": "ok",
        "service": "AI CropGuard",
        "time": datetime.utcnow().isoformat() + "Z",
        "ports": {"frontend": 5175, "backend": 8002},
    }
