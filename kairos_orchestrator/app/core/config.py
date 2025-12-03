from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Kairos Orchestrator"
    API_V1_STR: str = "/api/v1"
    
    # Core Service (Phase 1) Connection
    CORE_SERVICE_URL: str = "http://api:8000/api/v1"
    
    # Vector DB (Weaviate)
    WEAVIATE_URL: str = "http://weaviate:8080"
    WEAVIATE_GRPC_URL: str = "weaviate:50051"
    
    # Model Config
    # using a small, fast model for CPU inference
    EMBEDDING_MODEL_NAME: str = "all-MiniLM-L6-v2" 

    # Intent Service Config
    INTENT_CACHE_TTL: int = 3600  # 1 hour
    INTENT_TIMEOUT_SECONDS: float = 0.5 # Strict 500ms SLA for LLM
    TELEMETRY_SAMPLE_RATE_SEARCH: float = 0.1  # Keep only 10% of searches
    TELEMETRY_SAMPLE_RATE_ERROR: float = 1.0   # Keep 100% of errors    
    # Telemetry
    KAFKA_TOPIC_SEARCH: str = "user_searches_v1"

    # Microservice URLs (Service Discovery via Docker DNS)
    CORE_SERVICE_URL: str = "http://kairos-core:8000/api/v1"
    KERNEL_SERVICE_URL: str = "http://kairos-kernel:8000/api/v1"
    
    SERVICE_TIMEOUT: float = 1.0 # 1 second max for internal calls

    class Config:
        env_file = ".env"

settings = Settings()