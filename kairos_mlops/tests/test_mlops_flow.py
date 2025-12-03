import os
import pytest
from src.pipeline.train_task import TrainingPipeline
from src.registry.manager import registry
from src.router.splitter import TrafficSplitter

def test_full_retraining_cycle():
    # 1. Train
    pipeline = TrainingPipeline()
    output_model = "test_model.onnx"
    pipeline.run(None, output_model)
    
    assert os.path.exists(output_model)
    
    # 2. Register
    staged = registry.register_staging(output_model, {"env": "test"})
    assert "staging" in staged
    
    # 3. Promote
    registry.promote_to_prod(staged)
    assert os.path.exists("model_store/prod/ranker_v_latest.onnx")
    
    # Cleanup
    if os.path.exists(output_model):
        os.remove(output_model)

def test_traffic_splitting():
    # Setup Router: 20% traffic to Model B
    router = TrafficSplitter("model_a.onnx", "model_b.onnx", split_ratio=0.2)
    
    # User 123 -> Hashing Logic
    # We test determinism
    model_1 = router.get_model("user_123")
    model_2 = router.get_model("user_123")
    
    assert model_1.model_name == model_2.model_name
    
    # Test statistical distribution (Roughly)
    count_b = 0
    total = 1000
    for i in range(total):
        cfg = router.get_model(f"user_{i}")
        if cfg.model_name == "challenger_v2":
            count_b += 1
            
    # Should be roughly 200 (allow variance)
    assert 150 < count_b < 250