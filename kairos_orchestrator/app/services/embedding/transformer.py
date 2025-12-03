from sentence_transformers import SentenceTransformer
from app.core.config import settings
import json
import hashlib
import redis.asyncio as redis
from app.core.config import settings
from app.core.logging import logger

class EmbeddingService:
    _model_instance = None
    _redis = None

    @classmethod
    def initialize(cls):
        if cls._model is None:
            # Load standard model
            base_model = SentenceTransformer(settings.EMBEDDING_MODEL_NAME)
            
            # OPTIMIZATION: Quantize the underlying PyTorch module
            # This makes the linear layers use INT8 instead of Float32
            cls._model = torch.quantization.quantize_dynamic(
                base_model, {torch.nn.Linear}, dtype=torch.qint8
            )
            
            cls._executor = ThreadPoolExecutor(max_workers=2)
        cls._redis = redis.from_url(f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}")

    @classmethod
    def get_model(cls):
        """Singleton pattern to load model once."""
        if cls._model_instance is None:
            # Load model optimized for semantic search
            cls._model_instance = SentenceTransformer(settings.EMBEDDING_MODEL_NAME)
        return cls._model_instance

    @classmethod
    async def encode(cls, text: str) -> list[float]:
        # OPTIMIZATION: Check Cache First
        # Normalize text to increase hit rate
        clean_text = text.strip().lower()
        text_hash = hashlib.sha256(clean_text.encode()).hexdigest()
        cache_key = f"emb:{text_hash}"

        if cls._redis:
            cached_vector = await cls._redis.get(cache_key)
            if cached_vector:
                logger.info("embedding_cache_hit", query=clean_text)
                return json.loads(cached_vector)

        # Cache Miss: Compute
        loop = asyncio.get_running_loop()
        vector = await loop.run_in_executor(cls._executor, cls._model.encode, text)
        vector_list = vector.tolist()

        # Write to Cache (TTL: 24 hours)
        if cls._redis:
            await cls._redis.set(cache_key, json.dumps(vector_list), ex=86400)
            
        return vector_list

embedding_service = EmbeddingService()