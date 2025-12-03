from pydantic import BaseModel, Field, IPvAnyAddress
from typing import List, Optional, Dict, Any
import time

class BaseEvent(BaseModel):
    event_id: str
    timestamp_ms: int = Field(default_factory=lambda: int(time.time() * 1000))
    correlation_id: str
    service: str = "kairos_orchestrator"

class SearchEvent(BaseEvent):
    """Schema definition for Search Telemetry - ensuring clean data in Data Lake."""
    query_raw: str
    intent_category: str
    intent_latency_ms: int
    total_latency_ms: int
    result_count: int
    top_results_ids: List[int]
    client_ip: str
    user_id: Optional[str] = None