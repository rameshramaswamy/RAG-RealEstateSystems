import asyncio
from concurrent.futures import ThreadPoolExecutor
import random
import onnxruntime as ort
import numpy as np
from app.core.config import settings
from app.core.logging import logger

class RankingService:
    _session = None
    _executor = None

    @classmethod
    def load_model(cls):
        try:
            # Load the QUANTIZED model
            model_path = "model_artifacts/ranker_v1.quant.onnx" 
            cls._session = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])
            
            # Create a dedicated thread pool for CPU-bound inference
            cls._executor = ThreadPoolExecutor(max_workers=4)
            logger.info("model_loaded", path=model_path, quantized=True)
        except Exception as e:
            logger.error("model_load_failed", error=str(e))

    @classmethod
    async def rerank(cls, candidates: list, demand_features: dict) -> list:
        if cls._session is None: return candidates

        # 1. Prepare Data (CPU Fast)
        # OPTIMIZATION: Vectorized Pre-processing
        if not candidates: return []
        
        # Create DataFrame (Zero-copy if possible, but creates internal copy usually)
        # Much faster than iterating list of dicts for field extraction
        df = pd.DataFrame(candidates)
        
        # Map demand features using map (vectorized lookup)
        # Assumes demand_features is a dict
        df['views'] = df['space_id'].map(demand_features).fillna(0).astype('float32')
        df['price'] = df['price'].astype('float32')
        df['relevance'] = df['relevance_score'].astype('float32')
        df['weekend'] = 0.0 # Placeholder
        
        # Extract numpy array directly
        input_tensor = df[['price', 'relevance', 'views', 'weekend']].values

        # 2. Inference (Offloaded to Thread Pool)
        # This allows the FastAPI event loop to handle other requests while ONNX crunch numbers
        loop = asyncio.get_running_loop()
        
        try:
            input_name = cls._session.get_inputs()[0].name
            
            # The actual blocking call happens in a separate thread
            predictions = await loop.run_in_executor(
                cls._executor,
                lambda: cls._session.run(None, {input_name: input_tensor})[0]
            )

            # 3. Assign Scores
            for i, c in enumerate(candidates):
                c["ai_score"] = float(predictions[i])

            sorted_candidates = sorted(candidates, key=lambda x: x.get("ai_score", 0), reverse=True)

                    # OPTIMIZATION: Epsilon-Greedy Exploration
            # If we don't explore, we create a feedback loop where only top items get data.
            if random.random() < settings.EXPLORATION_RATE:
                # Simple Strategy: Swap Rank 1 and Rank 2, or Randomize Top 5
                if len(sorted_candidates) >= 5:
                    # Take top 5
                    top_slice = sorted_candidates[:5]
                    # Shuffle them
                    random.shuffle(top_slice)
                    # Put them back
                    sorted_candidates[:5] = top_slice
                    
                    # Mark them so frontend/analytics knows this was an exploration test
                    for c in top_slice:
                        c["is_exploration"] = True
            return sorted_candidates
        except Exception as e:
            logger.error("inference_error", error=str(e))
            return candidates