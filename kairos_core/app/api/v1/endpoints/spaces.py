from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.db.session import get_db
from app.models.domain_models import Space
from app.schemas.schemas import SpaceCreate, SpaceResponse
from sqlalchemy import select
from app.core.limiter import limiter
from fastapi import Request
from fastapi import Query

from kairos_core.app.repositories.base import BaseRepository


router = APIRouter()

@router.post("/", response_model=SpaceResponse)
@limiter.limit("60/minute") # Allow 60 requests per minute per IP
async def create_space(space: SpaceCreate, db: AsyncSession = Depends(get_db)):
    new_space = Space(**space.model_dump())
    db.add(new_space)
    await db.commit()
    await db.refresh(new_space)
    return new_space

@router.get("/", response_model=List[SpaceResponse])
async def list_spaces(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Space).offset(skip).limit(limit))
    return result.scalars().all()

@router.get("/batch", response_model=List[SpaceResponse])
async def get_spaces_batch(
    ids: List[int] = Query(...), 
    db: AsyncSession = Depends(get_db)
):
    """Internal Microservice Endpoint: Get specific spaces by ID."""
    repo = BaseRepository(Space, db) # Or specialized SpaceRepository
    query = select(Space).where(Space.id.in_(ids))
    result = await db.execute(query)
    return result.scalars().all()