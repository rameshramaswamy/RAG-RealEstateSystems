from pydantic import BaseModel, Field
from typing import List, Optional, Literal

class UserIntent(BaseModel):
    category: Literal["workspace", "hotel", "gym", "wellness", "general"] = Field(
        ..., description="The type of space the user is looking for."
    )
    amenities: List[str] = Field(
        default=[], description="List of amenities explicitly or implicitly requested (e.g., 'quiet' -> 'soundproof')."
    )
    min_capacity: Optional[int] = Field(
        None, description="Number of people inferred from query."
    )
    max_price: Optional[float] = Field(
        None, description="Maximum price limit if mentioned."
    )
    urgency: Literal["low", "medium", "high"] = Field(
        "low", description="Urgency based on words like 'now', 'asap', 'tonight'."
    )
    search_query_optimized: str = Field(
        ..., description="A rewritten search query optimized for semantic search."
    )