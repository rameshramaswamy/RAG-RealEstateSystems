from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.config import settings
from app.db.session import engine, Base
from app.api.v1.endpoints import spaces, bookings
from fastapi.middleware.gzip import GZipMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.core.limiter import limiter
import asyncio
import signal
from app.core.logging import logger
from app.api.v1.endpoints import system

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("startup", msg="Kairos Core starting up...")
    
    # Yield control to the application
    yield
    
    # Shutdown
    logger.info("shutdown", msg="Kairos Core shutting down...")
    # Close DB Engine explicitly
    await engine.dispose()
    # Close Redis explicitly
    await app.state.limiter.storage.storage.close()
    logger.info("shutdown_complete", msg="Connections closed gracefully")

app = FastAPI(
    title=settings.PROJECT_NAME,
    lifespan=lifespan
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(GZipMiddleware, minimum_size=1000)

# Mount Routers
app.include_router(spaces.router, prefix="/api/v1/spaces", tags=["Spaces"])
app.include_router(bookings.router, prefix="/api/v1/bookings", tags=["Bookings"])
app.include_router(system.router, tags=["System"])

@app.get("/health")
def health_check():
    return {"status": "ok", "phase": "1 - Transactional Backbone"}