import hashlib
import structlog
from dataclasses import dataclass
from typing import Optional

logger = structlog.get_logger()

@dataclass
class ModelConfig:
    model_name: str
    path: str
    is_shadow: bool = False

class TrafficSplitter:
    """
    Deterministic A/B Testing Router based on User ID hashing.
    Ensures the same user always gets the same model version (Sticky Sessions).
    """
    def __init__(self, model_a_path: str, model_b_path: str, split_ratio: float = 0.1):
        self.model_a = ModelConfig("control_v1", model_a_path)
        self.model_b = ModelConfig("challenger_v2", model_b_path)
        self.split_ratio = split_ratio # 10% to Model B

    def get_model(self, user_id: str) -> ModelConfig:
        """
        Returns the model configuration for a specific user.
        """
        # 1. Deterministic Hash: MD5(user_id) -> Integer
        hash_val = int(hashlib.md5(str(user_id).encode()).hexdigest(), 16)
        
        # 2. Normalize to 0.0 - 1.0
        normalized = (hash_val % 100) / 100.0
        
        # 3. Routing Logic
        if normalized < self.split_ratio:
            logger.info("ab_test_route", user_id=user_id, model="B")
            return self.model_b
        else:
            # logger.debug("ab_test_route", user_id=user_id, model="A")
            return self.model_a

    def should_shadow(self) -> bool:
        """
        Shadow Mode: Run Model B in background for ALL requests?
        """
        return True