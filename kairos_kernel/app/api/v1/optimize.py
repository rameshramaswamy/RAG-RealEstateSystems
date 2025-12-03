from fastapi import APIRouter, HTTPException
from app.schemas.kernel import RankRequest, RankResponse
from app.ranking.predictor import ranking_service
from app.pricing.engine import pricing_engine
from app.features.store import feature_store
from app.core.logging import logger

router = APIRouter()

@router.post("/optimize", response_model=RankResponse)
async def optimize_results(payload: RankRequest):
    candidates_dict = [c.model_dump() for c in payload.candidates]
    space_ids = [c["space_id"] for c in candidates_dict]
    
    # 1. Robust Feature Retrieval
    try:
        demand_data = await feature_store.get_demand_features(space_ids)
    except Exception as e:
        logger.error("feature_store_failure", error=str(e))
        # Fallback: Assume 0 demand, don't fail request
        demand_data = {sid: 0 for sid in space_ids}

    # 2. Ranking (ONNX)
    ranked_candidates = ranking_service.rerank(candidates_dict, demand_data)
    
    # 3. Dynamic Pricing (With Guardrails)
    final_results = []
    for item in ranked_candidates:
        view_count = demand_data.get(item["space_id"], 0)
        
        pricing_result = pricing_engine.calculate_dynamic_price(
            base_price=item["price"],
            view_count=view_count,
            intent_urgency=payload.intent_urgency
        )
        
        # Attach pricing meta-data for frontend "deal tags"
        item["price"] = pricing_result["final_price"]
        item["pricing_meta"] = {
            "original_price": pricing_result["original_price"],
            "discount_applied": pricing_result["multiplier_applied"] < 1.0,
            "surge_applied": pricing_result["multiplier_applied"] > 1.0,
            "reasons": pricing_result["reasons"]
        }
        
        final_results.append(item)
        
    return {"ranked_candidates": final_results}