import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_create_and_book_space():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # 1. Create a Space
        space_payload = {
            "name": "Test Hotel Room",
            "space_type": "HOTEL",
            "latitude": 40.7128,
            "longitude": -74.0060,
            "base_price": 100.0,
            "attributes": {"wifi": True}
        }
        response = await ac.post("/api/v1/spaces/", json=space_payload)
        assert response.status_code == 200
        space_id = response.json()["id"]

        # 2. Book the Space
        booking_payload = {
            "space_id": space_id,
            "start_time": "2023-12-01T10:00:00",
            "end_time": "2023-12-01T12:00:00"
        }
        response = await ac.post("/api/v1/bookings/", json=booking_payload)
        assert response.status_code == 200
        data = response.json()
        
        # Verify Logic
        assert data["status"] == "REQUESTED"
        assert data["total_price"] == 200.0 # 2 hours * $100