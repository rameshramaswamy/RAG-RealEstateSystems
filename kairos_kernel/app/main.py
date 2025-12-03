from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api.v1 import optimize
from app.ranking.predictor import ranking_service
from app.features.store import feature_store
from app.ranking.predictor import ranking_service
from app.core.logging import setup_logging
from app.api.v1 import admin
from app.core.logging import logger

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load Model on Startup
    setup_logging()
    ranking_service.load_model()
    # 2. OPTIMIZATION: Warmup Inference
    # Run a fake prediction so memory buffers are allocated before traffic hits
    logger.info("model_warmup_start")
    try:
        dummy_candidates = [{"space_id": 0, "price": 100, "relevance_score": 0.5}]
        dummy_features = {0: 10}
        await ranking_service.rerank(dummy_candidates, dummy_features)
        logger.info("model_warmup_complete")
    except Exception as e:
        logger.warning("model_warmup_failed", error=str(e))
    yield
    # Cleanup Redis
    await feature_store.close()

app = FastAPI(title="Kairos AI Kernel", lifespan=lifespan)
app.include_router(optimize.router, prefix="/api/v1", tags=["Optimization"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin"])
@app.get("/health")
def health():
    return {"status": "ok", "phase": "4 - AI Kernel"}