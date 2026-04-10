"""Unit tests for preprocessing pipeline."""
import sys; sys.path.insert(0, ".")
import numpy as np, pytest
from preprocessing.preprocessor import GTSRBPreprocessor


def test_train_transform_returns_tensor():
    import torch
    pre = GTSRBPreprocessor(img_size=48)
    tf  = pre.get_transform("train")
    img = np.random.randint(0, 255, (60, 60, 3), dtype=np.uint8)
    out = tf(image=img)["image"]
    assert out.shape == (3, 48, 48), f"Got {out.shape}"
    assert isinstance(out, torch.Tensor)

def test_val_transform_deterministic():
    pre = GTSRBPreprocessor(img_size=48)
    tf  = pre.get_transform("val")
    img = np.random.randint(0, 255, (60, 60, 3), dtype=np.uint8)
    a   = tf(image=img)["image"]
    b   = tf(image=img)["image"]
    assert (a == b).all(), "Val transform should be deterministic"

def test_metadata_save(tmp_path):
    import json
    pre  = GTSRBPreprocessor(img_size=48)
    path = str(tmp_path / "meta.json")
    pre.save_metadata(path)
    with open(path) as f:
        meta = json.load(f)
    assert meta["img_size"] == 48
    assert len(meta["mean"]) == 3
