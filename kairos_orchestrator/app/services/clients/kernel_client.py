import httpx
from app.core.config import settings
from app.core.logging import logger

class KernelClient:
    def __init__(self):
        self.client = httpx.AsyncClient(
            base_url=settings.KERNEL_SERVICE_URL, 
            timeout=settings.SERVICE_TIMEOUT
        )

    async def optimize_ranking(self, candidates: list[dict], urgency: str) -> list[dict]:
        """Send candidates to AI Kernel for XGBoost Ranking & Dynamic Pricing."""
        if not candidates: return []

        payload = {
            "intent_urgency": urgency,
            "candidates": candidates
        }
        
        try:
            response = await self.client.post("/optimize", json=payload)
            response.raise_for_status()
            data = response.json()
            return data.get("ranked_candidates", [])
        except Exception as e:
            logger.error("kernel_service_failure", error=str(e))
            # Fallback: Return original candidates un-ranked
            return candidates

    async def close(self):
        await self.client.aclose()

kernel_client = KernelClient()