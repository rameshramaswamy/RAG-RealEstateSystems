import httpx
from app.core.config import settings

class CoreClient:
    """Client to talk to Phase 1 (Kairos Core)."""
    
    async def get_space_details(self, space_ids: list[int]):
        # In a real scenario, Core would have a bulk fetch endpoint.
        # For now, we assume the Vector DB has enough metadata to display the search card.
        # This function serves as a placeholder for fetching real-time availability.
        pass