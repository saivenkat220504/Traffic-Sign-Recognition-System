#!/usr/bin/env python3
"""
Main training entry-point.
Usage:
    python scripts/train.py --config configs/config.yaml
    python scripts/train.py --config configs/config.yaml --device cpu
"""
import sys, argparse, yaml, torch, random, numpy as np
sys.path.insert(0, ".")

from models.cnn_architecture import TrafficSignCNN
from datasets.data_loader import create_data_loaders
from training.trainer import TrafficSignTrainer


def set_seed(seed=42):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(seed)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/config.yaml")
    parser.add_argument("--device", default=None,
                        help="Override device (cuda/cpu)")
    args = parser.parse_args()

    with open(args.config) as f:
        cfg = yaml.safe_load(f)

    set_seed(cfg["project"].get("seed", 42))
    device = args.device or cfg["training"].get("device", "cpu")
    if device == "cuda" and not torch.cuda.is_available():
        print("CUDA not available — falling back to CPU"); device = "cpu"
    print(f"Device: {device}")

    model = TrafficSignCNN(
        num_classes=cfg["data"]["num_classes"],
        dropout=cfg["model"]["dropout"],
        use_cbam=cfg["model"]["use_cbam"],
    )
    total = sum(p.numel() for p in model.parameters())
    print(f"Model params: {total:,}")

    train_loader, val_loader, _ = create_data_loaders(cfg)
    trainer = TrafficSignTrainer(model, cfg, device=device)
    trainer.fit(train_loader, val_loader)


if __name__ == "__main__":
    main()
