from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api.v1 import search
from app.services.vector.weaviate_client import VectorDBService
from app.services.telemetry.kafka_producer import telemetry
from app.middleware.correlation import CorrelationIdMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    # On startup, ensure Vector DB schema exists
    try:
        await telemetry.start()
        svc = VectorDBService()
        svc.init_schema()
        svc.close()
    except Exception as e:
        print(f"Warning: Could not connect to Weaviate on startup: {e}")
    yield
    await telemetry.stop()

app = FastAPI(title="Kairos Orchestrator", lifespan=lifespan)
app.add_middleware(CorrelationIdMiddleware)
app.include_router(search.router, prefix="/api/v1/search", tags=["Search"])

@app.get("/health")
def health():
    return {"status": "ok", "phase": "2 - Orchestration"}