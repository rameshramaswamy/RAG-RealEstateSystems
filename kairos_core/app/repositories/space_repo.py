import json
from app.repositories.base import BaseRepository
from app.models.domain_models import Space
from app.core.cache import cache

class SpaceRepository(BaseRepository[Space]):
    def __init__(self, db):
        super().__init__(Space, db)

    async def get_cached(self, space_id: int) -> Space:
        # 1. Try Cache
        cache_key = f"space:{space_id}"
        cached_data = await cache.get(cache_key)
        
        if cached_data:
            # Deserialize and return (Simplified for brevity)
            data = json.loads(cached_data)
            return Space(**data)

        # 2. Fallback to DB
        space = await self.get(space_id)
        
        if space:
            # 3. Write to Cache (Valid for 5 minutes)
            # Convert SQLAlchemy model to dict (Need a helper in real app)
            space_dict = {k: v for k, v in space.__dict__.items() if not k.startswith('_')}
            await cache.set(cache_key, space_dict, expire=300)
            
        return space
    
    async def get_batch(self, space_ids: list[int]) -> list[Space]:
        query = select(self.model).where(self.model.id.in_(space_ids))
        result = await self.db.execute(query)
        return result.scalars().all()