"""Miscellaneous utility helpers."""
import json, yaml, torch, random, numpy as np

def load_yaml(path):
    with open(path) as f: return yaml.safe_load(f)

def save_json(obj, path):
    with open(path, "w") as f: json.dump(obj, f, indent=2)

def set_seed(seed=42):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(seed)

def count_params(model):
    return sum(p.numel() for p in model.parameters() if p.requires_grad)
