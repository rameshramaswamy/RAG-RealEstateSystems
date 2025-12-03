from fastapi import HTTPException, status
from app.repositories.booking_repo import BookingRepository
from app.repositories.base import BaseRepository
from app.models.domain_models import Space, BookingStatus
from app.schemas.schemas import BookingCreate
from app.core.logging import logger
from sqlalchemy import select, and_, or_
from app.models.domain_models import Booking, BookingStatus

class BookingService:
    def __init__(self, booking_repo: BookingRepository, space_repo: BaseRepository[Space]):
        self.booking_repo = booking_repo
        self.space_repo = space_repo

    async def create_booking_logic(self, user_id: int, booking_data: BookingCreate):
        log = logger.bind(user_id=user_id, space_id=booking_data.space_id)

        # OPTIMIZATION: Overlap Check Strategy
        # 1. Start Transaction (Implicit in FastAPI dependency injection of db session)
        
        # 2. Lock the space row to prevent concurrent booking attempts on the same space
        # This serializes requests for this specific space only.
        space = await self.space_repo.get(booking_data.space_id, with_for_update=True)
        
        if not space:
            raise HTTPException(status_code=404, detail="Space not found")

        # 3. Check for Overlapping Bookings (The "Anti-Double-Booking" Logic)
        # Query: Find any booking for this space that overlaps with the requested window
        # Logic: (StartA < EndB) and (EndA > StartB)
        query = select(Booking).where(
            and_(
                Booking.space_id == booking_data.space_id,
                Booking.status.in_([BookingStatus.CONFIRMED, BookingStatus.PAID]),
                Booking.start_time < booking_data.end_time,
                Booking.end_time > booking_data.start_time
            )
        )
        existing_booking = await self.booking_repo.db.execute(query)
        if existing_booking.scalar_one_or_none():
            raise HTTPException(status_code=409, detail="Time slot already booked")
            
        total_price = round(space.base_price * duration, 2)

        # 3. Persistence
        booking_dict = {
            "user_id": user_id,
            "space_id": booking_data.space_id,
            "start_time": booking_data.start_time,
            "end_time": booking_data.end_time,
            "total_price": total_price,
            "status": BookingStatus.REQUESTED
        }
        
        new_booking = await self.booking_repo.create(booking_dict)
        log.info("booking_created", booking_id=new_booking.id, price=total_price)
        return new_booking