import weaviate
import weaviate.classes.config as wvc
from app.core.config import settings

class VectorDBService:
    def __init__(self):
        self.client = weaviate.connect_to_local(
            host=settings.WEAVIATE_URL.split("://")[1].split(":")[0],
            port=8080,
            grpc_port=50051
        )

    def init_schema(self):
        """Initialize the collection schema if it doesn't exist."""
        if not self.client.collections.exists("Space"):
            self.client.collections.create(
                name="Space",
                vector_index_config=wvc.Configure.VectorIndex.hnsw(
                    distance_metric=wvc.VectorDistances.COSINE,
                    
                    # 'ef_construction': Controls index build quality. 
                    # Higher = slower import, but better search accuracy.
                    # Default is 128. We use 128 for real estate (need good accuracy).
                    ef_construction=128,
                    
                    # 'max_connections': Max edges per node in the graph.
                    # Default is 64. 
                    max_connections=64,
                    
                    # 'ef': Search time queue size.
                    # Higher = more accurate search, slightly higher latency.
                    # -1 means let Weaviate manage it dynamically.
                    ef=-1,
                    
                    # 'dynamic_ef_min': If dynamic, never go below this queue size
                    dynamic_ef_min=100
                ),
                vectorizer_config=wvc.Configure.Vectorizer.none(), # We provide our own vectors
                properties=[
                    wvc.Property(name="space_id", data_type=wvc.DataType.INT),
                    wvc.Property(name="name", data_type=wvc.DataType.TEXT),
                    wvc.Property(name="description", data_type=wvc.DataType.TEXT),
                    wvc.Property(name="space_type", data_type=wvc.DataType.TEXT),
                    wvc.Property(name="price", data_type=wvc.DataType.NUMBER),
                ]
            )
            print("✅ Weaviate Schema 'Space' created.")

    def upsert_space(self, space_data: dict, vector: list[float]):
        spaces = self.client.collections.get("Space")
        # Upsert logic
        spaces.data.insert(
            properties=space_data,
            vector=vector
        )

    async def search(self, query_text: str, query_vector: list[float], limit: int = 10, offset: int = 0):
        """
        OPTIMIZATION: Hybrid Search (Sparse + Dense)
        alpha=0.5 means equal weight to Keywords (BM25) and Vectors (Semantic).
        """
        spaces = self.client.collections.get("Space")
        
        # Weaviate v4 Hybrid Query
        response = await spaces.query.hybrid(
            query=query_text,           # For BM25 (Keyword match)
            vector=query_vector,        # For Semantic match
            limit=limit,
            offset=offset,
            alpha=0.5,                  # Balance: Adjust based on testing (0.75 favors vector)
            return_metadata=MetadataQuery(score=True, explain_score=True)
        )
        return response.objects

    def close(self):
        self.client.close()

# Dependency
def get_vector_service():
    service = VectorDBService()
    try:
        yield service
    finally:
        service.close()