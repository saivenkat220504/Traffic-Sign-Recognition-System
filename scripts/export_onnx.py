#!/usr/bin/env python3
"""
Export trained PyTorch model to ONNX with metadata.
Usage:
    python scripts/export_onnx.py --checkpoint checkpoints/best_model.pth
"""
import sys, argparse, json, yaml, torch
sys.path.insert(0, ".")

from models.cnn_architecture import TrafficSignCNN
from datasets.gtsrb_dataset import CLASS_NAMES
from preprocessing.preprocessor import GTSRB_MEAN, GTSRB_STD


def export(checkpoint_path, config_path, output="outputs/onnx/model.onnx"):
    with open(config_path) as f:
        cfg = yaml.safe_load(f)

    ckpt = torch.load(checkpoint_path, map_location="cpu")
    model = TrafficSignCNN(num_classes=cfg["data"]["num_classes"],
                           use_cbam=cfg["model"]["use_cbam"])
    model.load_state_dict(ckpt["model_state_dict"])
    model.eval()

    img_size = cfg["data"]["img_size"]
    dummy    = torch.randn(1, 3, img_size, img_size)

    torch.onnx.export(
        model, dummy, output,
        export_params=True, opset_version=14,
        do_constant_folding=True,
        input_names=["input"], output_names=["output"],
        dynamic_axes={"input": {0: "batch"}, "output": {0: "batch"}},
    )
    print(f"ONNX model saved → {output}")

    meta = {
        "img_size"   : img_size,
        "mean"       : GTSRB_MEAN,
        "std"        : GTSRB_STD,
        "num_classes": 43,
        "class_names": {str(k): v for k, v in CLASS_NAMES.items()},
        "version"    : "1.0.0",
    }
    meta_path = output.replace(".onnx", "_metadata.json")
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)
    print(f"Metadata saved → {meta_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--config",     default="configs/config.yaml")
    parser.add_argument("--output",     default="outputs/onnx/model.onnx")
    args = parser.parse_args()
    export(args.checkpoint, args.config, args.output)
