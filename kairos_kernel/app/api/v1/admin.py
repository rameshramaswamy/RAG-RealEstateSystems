from fastapi import APIRouter, HTTPException, status
from app.ranking.predictor import ranking_service
from app.core.logging import logger

router = APIRouter()

@router.post("/reload-model")
async def reload_model():
    """
    Triggers a reload of the ONNX model from disk.
    Used by CD pipelines after pushing new artifacts.
    """
    try:
        # Re-initialize the session
        ranking_service.load_model()
        return {"status": "success", "message": "Model reloaded successfully"}
    except Exception as e:
        logger.error("hot_reload_failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="Failed to reload model"
        )