"""Integration-style tests for inference paths."""
import sys; sys.path.insert(0, ".")
import torch, numpy as np
from models.cnn_architecture import TrafficSignCNN
from preprocessing.preprocessor import GTSRBPreprocessor
from datasets.gtsrb_dataset import CLASS_NAMES
from inference.realtime_inference import RealtimeInference


def make_dummy_frame(h=480, w=640):
    import numpy as np
    return np.random.randint(0, 255, (h, w, 3), dtype=np.uint8)

def test_single_predict():
    model = TrafficSignCNN(43, use_cbam=True)
    pre   = GTSRBPreprocessor(48)
    rt    = RealtimeInference(model, pre, CLASS_NAMES, device="cpu", conf_threshold=0.0)
    result = rt.predict(make_dummy_frame())
    assert "class_id"   in result
    assert "confidence" in result
    assert "latency_ms" in result
    assert 0 <= result["class_id"] < 43

def test_smoothed_predict():
    model = TrafficSignCNN(43, use_cbam=True)
    pre   = GTSRBPreprocessor(48)
    rt    = RealtimeInference(model, pre, CLASS_NAMES, device="cpu",
                              conf_threshold=0.0, temporal_window=3)
    for _ in range(5):
        result = rt.predict_smoothed(make_dummy_frame())
    assert 0 <= result["class_id"] < 43
