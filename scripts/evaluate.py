#!/usr/bin/env python3
"""
Evaluate a trained checkpoint on the test set.
Generates confusion matrix, per-class metrics, calibration curve and Grad-CAM failures.

Usage:
    python scripts/evaluate.py --checkpoint checkpoints/best_model.pth
    python scripts/evaluate.py --checkpoint checkpoints/best_model.pth --gradcam
"""
import sys, argparse, yaml, torch
sys.path.insert(0, ".")

from models.cnn_architecture import TrafficSignCNN
from datasets.data_loader import create_data_loaders
from datasets.gtsrb_dataset import CLASS_NAMES
from evaluation.evaluator import ModelEvaluator
from evaluation.gradcam import run_gradcam_on_failures


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--config",     default="configs/config.yaml")
    parser.add_argument("--gradcam",    action="store_true",
                        help="Generate Grad-CAM for failure cases")
    parser.add_argument("--device",     default=None)
    args = parser.parse_args()

    with open(args.config) as f:
        cfg = yaml.safe_load(f)

    device = args.device or cfg["training"].get("device","cpu")
    if device == "cuda" and not torch.cuda.is_available(): device = "cpu"

    ckpt  = torch.load(args.checkpoint, map_location=device)
    model = TrafficSignCNN(num_classes=cfg["data"]["num_classes"],
                           use_cbam=cfg["model"]["use_cbam"])
    model.load_state_dict(ckpt["model_state_dict"])
    print(f"Loaded checkpoint (epoch {ckpt['epoch']}, val_acc={ckpt['val_acc']:.2f}%)")

    _, _, test_loader = create_data_loaders(cfg)
    evaluator = ModelEvaluator(model, test_loader, CLASS_NAMES, device=device,
                               output_dir=cfg["evaluation"]["output_dir"])
    metrics = evaluator.evaluate()

    if args.gradcam:
        run_gradcam_on_failures(model, test_loader, CLASS_NAMES,
                                out_dir=cfg["evaluation"]["output_dir"]+"/gradcam",device=device)

    print("\n=== Summary ===")
    print(f"Accuracy : {metrics['accuracy']:.2f}%")
    print(f"Macro F1 : {metrics['macro_f1']:.4f}")


if __name__ == "__main__":
    main()
