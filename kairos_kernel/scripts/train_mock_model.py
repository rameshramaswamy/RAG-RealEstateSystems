import xgboost as xgb
import numpy as np
import os
import onnxmltools
from onnxmltools.convert.common.data_types import FloatTensorType
import onnxmltools
from onnxmltools.convert.common.data_types import FloatTensorType
from onnxruntime.quantization import quantize_dynamic, QuantType

def train_and_export():
    print("🧠 Training & Exporting ONNX Model...")
    
    # 1. Train XGBoost
    # Features: [price, relevance_score, popularity_views, is_weekend]
    X = np.array([
        [100, 0.9, 50, 0], 
        [200, 0.5, 10, 0],
        [150, 0.8, 100, 1],
        [300, 0.3, 5, 1]
    ], dtype=np.float32)
    y = np.array([1, 0, 1, 0])
    
    model = xgb.XGBRanker(
        objective='rank:pairwise',
        learning_rate=0.1,
        n_estimators=100,
        tree_method="hist"
    )
    model.fit(X, y, group=[4])
    
    # 1. Save Float32 ONNX
    float_model_path = "model_artifacts/ranker_v1.onnx"
    quant_model_path = "model_artifacts/ranker_v1.quant.onnx"
    
    with open(float_model_path, "wb") as f:
        f.write(onnx_model.SerializeToString())
        
    # 2. OPTIMIZATION: Dynamic Quantization to INT8
    print("📉 Quantizing model to INT8...")
    quantize_dynamic(
        model_input=float_model_path,
        model_output=quant_model_path,
        weight_type=QuantType.QUInt8 # Unsigned 8-bit integers
    )
    
    print(f"✅ Quantized model saved to {quant_model_path}")
    print("✅ Model exported to model_artifacts/ranker_v1.onnx")

if __name__ == "__main__":
    train_and_export()