import sys
import os

# Add parent dir to path to import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.embedding.transformer import embedding_service
from app.services.vector.weaviate_client import VectorDBService

# Mock Inventory Data (In prod, this pulls from Postgres via Core API)
mock_inventory = [
    {
        "id": 1, 
        "name": "Zen Yoga Studio", 
        "description": "A quiet, wooden floor studio with natural light perfect for yoga and meditation.", 
        "type": "WELLNESS", 
        "price": 50.0
    },
    {
        "id": 2, 
        "name": "Downtown Exec Boardroom", 
        "description": "High-tech meeting room with video conferencing, soundproofing, and ergonomic chairs.", 
        "type": "WORKSPACE", 
        "price": 150.0
    },
    {
        "id": 3, 
        "name": "Cozy Loft for Creatives", 
        "description": "Relaxed atmosphere, bean bags, whiteboard walls, and coffee machine. Great for brainstorming.", 
        "type": "WORKSPACE", 
        "price": 80.0
    },
    {
        "id": 4, 
        "name": "Industrial Gym Space", 
        "description": "Raw concrete look, heavy weights, crossfit setup, loud music allowed.", 
        "type": "GYM", 
        "price": 40.0
    }
]

def ingest_data():
    print("🚀 Starting Batch Ingestion...")
    
    vector_db = VectorDBService()
    vector_db.init_schema()
    
    # OPTIMIZATION: Use Context Manager for Batching
    # Weaviate v4 handles the logic (buffer size, connection limit) automatically
    spaces_col = vector_db.client.collections.get("Space")
    
    with spaces_col.batch.dynamic() as batch:
        for i, item in enumerate(mock_inventory):
            # 1. Embed
            text_to_embed = f"{item['name']} {item['description']} {item['type']}"
            vector = embedding_service.encode(text_to_embed)
            
            # 2. Add to Batch (Not sent immediately)
            batch.add_object(
                properties={
                    "space_id": item["id"],
                    "name": item["name"],
                    "description": item["description"],
                    "space_type": item["type"],
                    "price": item["price"]
                },
                vector=vector
            )
            
            if i % 100 == 0:
                print(f"   Queued {i} items...")

    # Batch context manager exits -> flushes remaining objects automatically
    
    if vector_db.client.batch.failed_objects:
        print(f"❌ Errors: {vector_db.client.batch.failed_objects}")
    else:
        print("✅ Batch Ingestion Complete without errors.")
        
    vector_db.close()


if __name__ == "__main__":
    ingest_data()