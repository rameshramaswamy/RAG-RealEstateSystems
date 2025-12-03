from app.repositories.base import BaseRepository
from app.models.domain_models import Booking

class BookingRepository(BaseRepository[Booking]):
    def __init__(self, db):
        super().__init__(Booking, db)
    
    # Custom queries specific to Bookings can go here
    # e.g., async def get_by_user(self, user_id: int)...