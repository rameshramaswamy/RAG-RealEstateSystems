import redis.asyncio as redis
from cachetools import TTLCache
from app.core.config import settings

class FeatureStore:
    def __init__(self):
        self.redis = redis.from_url(f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}", decode_responses=True)
        # OPTIMIZATION: L1 Cache (In-Memory)
        # Stores up to 1000 items for 10 seconds. 
        # Drastically reduces Redis network IO for viral items.
        self.local_cache = TTLCache(maxsize=1000, ttl=10)

    async def get_demand_features(self, space_ids: list[int]) -> dict:
        features = {}
        missing_ids = []

        # 1. Check L1 (Local Memory)
        for sid in space_ids:
            key = f"demand:views:{sid}"
            if key in self.local_cache:
                features[sid] = self.local_cache[key]
            else:
                missing_ids.append(sid)

        if not missing_ids:
            return features

        # 2. Check L2 (Redis) for missing items
        keys = [f"demand:views:{sid}" for sid in missing_ids]
        values = await self.redis.mget(keys)
        
        for sid, val in zip(missing_ids, values):
            count = int(val) if val else 0
            features[sid] = count
            # Populate L1
            self.local_cache[f"demand:views:{sid}"] = count
            
        return features