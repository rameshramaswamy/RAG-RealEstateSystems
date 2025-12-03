import httpx
from app.core.config import settings
from app.core.logging import logger

class CoreClient:
    def __init__(self):
        self.client = httpx.AsyncClient(
            base_url=settings.CORE_SERVICE_URL, 
            timeout=settings.SERVICE_TIMEOUT
        )

    async def get_spaces_details(self, space_ids: list[int]) -> list[dict]:
        """Fetch fresh details (inventory, base price) from Core."""
        if not space_ids: return []
        
        try:
            # Pass IDs as query params: ?ids=1&ids=2
            response = await self.client.get(
                "/spaces/batch", 
                params={"ids": space_ids}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error("core_service_failure", error=str(e))
            return [] # Fail safe: return empty list logic handled upstream

    async def close(self):
        await self.client.aclose()

core_client = CoreClient()