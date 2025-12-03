from typing import AsyncGenerator, Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import SessionLocal
from app.repositories.booking_repo import BookingRepository
from app.repositories.base import BaseRepository
from app.models.domain_models import Space
from app.services.booking_service import BookingService

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session

# Type Alias for DB Dependency
DBDep = Annotated[AsyncSession, Depends(get_db)]

def get_booking_service(db: DBDep) -> BookingService:
    return BookingService(
        booking_repo=BookingRepository(db),
        space_repo=BaseRepository(Space, db)
    )