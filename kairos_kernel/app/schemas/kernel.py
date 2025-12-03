from pydantic import BaseModel
from typing import List, Optional, Any

class CandidateSpace(BaseModel):
    space_id: int
    price: float
    relevance_score: float # From Vector Search
    attributes: Optional[dict] = {}

class RankRequest(BaseModel):
    candidates: List[CandidateSpace]
    intent_urgency: str = "low"

class RankResponse(BaseModel):
    ranked_candidates: List[dict] # Includes new prices