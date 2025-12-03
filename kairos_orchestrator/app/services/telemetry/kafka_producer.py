import json
import asyncio
import random
import time
from aiokafka import AIOKafkaProducer
from app.core.config import settings
from app.core.logging import logger
from app.services.telemetry.events import BaseEvent
import msgpack
class TelemetryService:
    def __init__(self):
        self.producer = None
        self.bootstrap_servers = "kafka:29092"
        self._buffer = []
        self._batch_size = 10
        self._last_flush = time.time()
        self._lock = asyncio.Lock()

    async def start(self):
        """Initialize Kafka Producer with compression for high throughput."""
        try:
            self.producer = AIOKafkaProducer(
                bootstrap_servers=self.bootstrap_servers,
                value_serializer=lambda v: msgpack.packb(v),
                compression_type="gzip",  # Optim: Save bandwidth
                acks=0 # Optim: Fire and forget (lowest latency) for non-critical logs
            )
            await self.producer.start()
            logger.info("kafka_connected")
        except Exception as e:
            logger.error("kafka_connection_failed", error=str(e))
            # In enterprise, we might fallback to logging to file if Kafka is down

    async def stop(self):
        if self.producer:
            await self.producer.stop()

    async def log_background(self, topic: str, event: BaseEvent):
        """
        OPTIMIZATION: Local Batching
        """
        if not self.producer: return
        
        if topic == settings.KAFKA_TOPIC_SEARCH:
            if random.random() > settings.TELEMETRY_SAMPLE_RATE_SEARCH:
                return # Skip this event to save space
        payload = event.model_dump(mode='json')
        
        async with self._lock:
            self._buffer.append((topic, payload))
            
            # Check flush conditions
            is_full = len(self._buffer) >= self._batch_size
            is_stale = (time.time() - self._last_flush) > 1.0 # 1 second max delay

            if is_full or is_stale:
                await self._flush()

    async def _flush(self):
        if not self._buffer: return
        
        # Create a batch of futures
        tasks = []
        for topic, payload in self._buffer:
            tasks.append(self.producer.send(topic, payload))
        
        # Reset buffer immediately
        self._buffer = []
        self._last_flush = time.time()
        
        # Await sending (in background)
        # We use gather to send parallel requests to Kafka broker
        await asyncio.gather(*tasks, return_exceptions=True)

telemetry = TelemetryService()