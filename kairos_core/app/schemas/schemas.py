from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any
from datetime import datetime
from app.models.domain_models import SpaceType, BookingStatus

# Space Schemas
class SpaceCreate(BaseModel):
    name: str
    description: Optional[str] = None
    space_type: SpaceType
    latitude: float
    longitude: float
    base_price: float
    attributes: Dict[str, Any] = {} # e.g. {"wifi": true, "capacity": 10}

class SpaceResponse(SpaceCreate):
    id: int
    class Config:
        from_attributes = True

# Booking Schemas
class BookingCreate(BaseModel):
    space_id: int
    start_time: datetime
    end_time: datetime

class BookingResponse(BookingCreate):
    id: int
    user_id: int
    status: BookingStatus
    total_price: float
    class Config:
        from_attributes = True