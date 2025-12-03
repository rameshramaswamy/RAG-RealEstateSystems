import pytest
from unittest.mock import AsyncMock, patch
from app.services.telemetry.kafka_producer import telemetry

@pytest.mark.asyncio
async def test_telemetry_flow():
    # Mock the internal producer to avoid needing real Kafka in unit tests
    telemetry.producer = AsyncMock()
    
    await telemetry.log_event("test_topic", {"foo": "bar"})
    
    # Verify call was made
    telemetry.producer.send_and_wait.assert_called_once()
    args = telemetry.producer.send_and_wait.call_args
    assert args[0][0] == "test_topic"
    assert args[0][1] == {"foo": "bar"}