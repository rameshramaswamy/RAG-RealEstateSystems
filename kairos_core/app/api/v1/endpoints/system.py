from fastapi import APIRouter, Depends, status, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.db.session import get_db
from app.core.cache import cache

router = APIRouter()

@router.get("/health/live")
async def liveness():
    """Kubernetes Liveness Probe: Is the binary running?"""
    return {"status": "ok"}

@router.get("/health/ready")
async def readiness(response: Response, db: AsyncSession = Depends(get_db)):
    """Kubernetes Readiness Probe: Can we serve traffic?"""
    health_status = {"db": "unknown", "cache": "unknown"}
    is_healthy = True

    # 1. Check DB
    try:
        await db.execute(text("SELECT 1"))
        health_status["db"] = "ok"
    except Exception:
        health_status["db"] = "error"
        is_healthy = False

    # 2. Check Redis
    try:
        if await cache.redis.ping():
            health_status["cache"] = "ok"
    except Exception:
        health_status["cache"] = "error"
        is_healthy = False

    if not is_healthy:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    
    return health_status