#!/usr/bin/env python3
"""
Run real-time webcam traffic sign recognition.
Usage:
    python scripts/run_webcam.py --checkpoint checkpoints/best_model.pth
"""
import sys, argparse, yaml, torch
sys.path.insert(0, ".")

from models.cnn_architecture import TrafficSignCNN
from preprocessing.preprocessor import GTSRBPreprocessor
from datasets.gtsrb_dataset import CLASS_NAMES
from inference.realtime_inference import RealtimeInference


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--config",     default="configs/config.yaml")
    parser.add_argument("--camera",     type=int, default=0)
    args = parser.parse_args()

    with open(args.config) as f:
        cfg = yaml.safe_load(f)

    device = "cpu"
    ckpt   = torch.load(args.checkpoint, map_location=device)
    model  = TrafficSignCNN(num_classes=43, use_cbam=cfg["model"]["use_cbam"])
    model.load_state_dict(ckpt["model_state_dict"])

    pre       = GTSRBPreprocessor(img_size=cfg["data"]["img_size"])
    inference = RealtimeInference(model, pre, CLASS_NAMES, device=device,
                                  conf_threshold=cfg["inference"]["confidence_threshold"],
                                  temporal_window=cfg["inference"]["temporal_window"])
    inference.run(camera_id=args.camera)


if __name__ == "__main__":
    main()
