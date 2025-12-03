import asyncio
import time
import uuid
from fastapi import APIRouter, Depends, Request, BackgroundTasks
from app.schemas.search import SearchQuery, SearchResult
from app.services.vector.weaviate_client import get_vector_service, VectorDBService
from app.services.intent.parser import intent_service
from app.services.embedding.transformer import embedding_service
from app.services.telemetry.kafka_producer import telemetry
from app.services.telemetry.events import SearchEvent
from app.services.clients.core_client import core_client
from app.services.clients.kernel_client import kernel_client

router = APIRouter()

@router.post("/", response_model=list[dict])
async def smart_search(
    req: SearchQuery, 
    request: Request,
    background_tasks: BackgroundTasks,
    vector_db: VectorDBService = Depends(get_vector_service)
):
    start_time = time.time()
    query_id = str(uuid.uuid4())
    
    # --- Step 1: Intent & Embedding (Parallel) ---
    intent_task = asyncio.create_task(intent_service.parse(req.query))
    vector_task = asyncio.create_task(embedding_service.encode(req.query))
    
    intent = await intent_task
    query_vector = await vector_task
    
    search_term = intent.search_query_optimized if intent else req.query
    urgency = intent.urgency if intent else "low"

    # --- Step 2: Semantic Retrieval (Vector DB) ---
    # We retrieve IDs and Relevance Scores
    vector_results = await vector_db.search(
        query_text=search_term,
        query_vector=query_vector,
        limit=req.limit
    )
    
    if not vector_results:
        return []

    # Map Vector Results to initial Candidate list
    # We rely on Vector DB for 'relevance_score' but Core for 'price'
    candidate_map = {
        obj.properties["space_id"]: round(obj.metadata.score or 0, 4)
        for obj in vector_results
    }
    found_ids = list(candidate_map.keys())

    # --- Step 3: Hydrate Data (Core Service) ---
    # Fetch real-time details (e.g., base_price might have changed in SQL DB)
    core_spaces = await core_client.get_spaces_details(found_ids)
    
    # Merge Data: Core Details + Vector Score
    kernel_candidates = []
    for space in core_spaces:
        sid = space["id"]
        kernel_candidates.append({
            "space_id": sid,
            "price": space["base_price"],
            "relevance_score": candidate_map.get(sid, 0),
            "attributes": space.get("attributes", {})
            # Kernel doesn't need name/desc, just math
        })

    # --- Step 4: AI Optimization (Kernel Service) ---
    # Reranks and applies Dynamic Pricing
    optimized_results = await kernel_client.optimize_ranking(
        candidates=kernel_candidates,
        urgency=urgency
    )

    # --- Step 5: Final Merge & Formatting ---
    # We merge the AI results (new price) back with Core results (name/desc)
    # Optimized results are already sorted by Kernel
    final_response = []
    core_lookup = {s["id"]: s for s in core_spaces}
    
    for opt in optimized_results:
        sid = opt["space_id"]
        original = core_lookup.get(sid)
        if not original: continue
        
        final_response.append({
            "id": sid,
            "name": original["name"],
            "description": original.get("description", ""),
            "space_type": original.get("space_type", ""),
            "display_price": opt["price"], # Dynamic Price
            "original_price": original["base_price"],
            "pricing_meta": opt.get("pricing_meta", {}), # Why it changed
            "ai_score": opt.get("ai_score", 0),
            "relevance": opt.get("relevance_score", 0)
        })

    # --- Step 6: Telemetry ---
    # Log asynchronously
    event = SearchEvent(
        event_id=query_id,
        correlation_id=request.headers.get("X-Correlation-ID", query_id),
        query_raw=req.query,
        intent_category=intent.category if intent else "unknown",
        intent_latency_ms=0, # skipped for brevity
        total_latency_ms=int((time.time() - start_time) * 1000),
        result_count=len(final_response),
        top_results_ids=[r["id"] for r in final_response[:5]],
        client_ip=request.client.host or "unknown"
    )
    background_tasks.add_task(
        telemetry.log_background, 
        topic="user_searches_v1", 
        event=event
    )

    return final_response