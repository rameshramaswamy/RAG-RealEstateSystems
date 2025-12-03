from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

    PROJECT_NAME: str = "Kairos AI Kernel"
    ENVIRONMENT: str = "production"
    
    # Redis
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    
    # Model Management
    MODEL_PATH: str = "model_artifacts/ranker_v1.onnx" # Changed to ONNX
    ENABLE_SHADOW_MODE: bool = False # If True, log predictions but don't reorder (Safety check)
    
    # Pricing Guardrails (Safety)
    MIN_PRICE_MULTIPLIER: float = 0.8  # Never discount more than 20%
    MAX_PRICE_MULTIPLIER: float = 2.0  # Never surge more than 2x
    DEMAND_THRESHOLD: int = 50
    EXPLORATION_RATE: float = 0.05 

settings = Settings()