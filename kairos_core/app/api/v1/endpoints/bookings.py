from fastapi import APIRouter, Depends
from app.schemas.schemas import BookingCreate, BookingResponse
from app.services.booking_service import BookingService
from app.api.deps import get_booking_service

router = APIRouter()

@router.post("/", response_model=BookingResponse, status_code=201)
async def create_booking(
    booking: BookingCreate, 
    service: BookingService = Depends(get_booking_service),
    # In real Auth, we would extract user_id from token here
    user_id: int = 1 
):
    """
    Create a new booking.
    """
    return await service.create_booking_logic(user_id, booking)