import shutil
import os
import time
import structlog
from pathlib import Path

logger = structlog.get_logger()

class ModelRegistry:
    def __init__(self, base_path: str = "model_store"):
        self.staging = Path(base_path) / "staging"
        self.prod = Path(base_path) / "prod"
        self.archive = Path(base_path) / "archive"
        
        # Ensure dirs exist
        for p in [self.staging, self.prod, self.archive]:
            p.mkdir(parents=True, exist_ok=True)

    def register_staging(self, model_path: str, version_meta: dict) -> str:
        """Move a trained model artifact to Staging."""
        filename = f"ranker_{int(time.time())}.onnx"
        dest = self.staging / filename
        shutil.copy(model_path, dest)
        logger.info("model_registered_staging", path=str(dest), meta=version_meta)
        return str(dest)

    def promote_to_prod(self, staging_path: str):
        """Promote a Staging model to Production (Atomic Switch)."""
        filename = os.path.basename(staging_path)
        dest = self.prod / "ranker_v_latest.onnx"
        
        # 1. Archive current prod if exists
        if dest.exists():
            archive_name = f"ranker_archived_{int(time.time())}.onnx"
            shutil.move(str(dest), str(self.archive / archive_name))
            
        # 2. Copy new model to prod
        shutil.copy(staging_path, dest)
        logger.info("model_promoted_prod", source=staging_path, dest=str(dest))

registry = ModelRegistry()