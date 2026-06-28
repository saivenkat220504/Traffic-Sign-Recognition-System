import os
import torch
import json
import sys

sys.path.insert(0, ".")
from models.cnn_architecture import TrafficSignCNN

CLASS_NAMES = {
    0: "Speed limit 20km/h",    1: "Speed limit 30km/h",
    2: "Speed limit 50km/h",    3: "Speed limit 60km/h",
    4: "Speed limit 70km/h",    5: "Speed limit 80km/h",
    6: "End speed limit 80km/h",7: "Speed limit 100km/h",
    8: "Speed limit 120km/h",   9: "No passing",
    10: "No passing >3.5t",     11: "Right-of-way at intersection",
    12: "Priority road",         13: "Yield",
    14: "Stop",                  15: "No vehicles",
    16: "Vehicles >3.5t prohibited", 17: "No entry",
    18: "General caution",       19: "Dangerous curve left",
    20: "Dangerous curve right", 21: "Double curve",
    22: "Bumpy road",            23: "Slippery road",
    24: "Road narrows right",    25: "Road work",
    26: "Traffic signals",       27: "Pedestrians",
    28: "Children crossing",     29: "Bicycles crossing",
    30: "Beware ice/snow",       31: "Wild animals crossing",
    32: "End speed+passing limits", 33: "Turn right ahead",
    34: "Turn left ahead",       35: "Ahead only",
    36: "Go straight or right",  37: "Go straight or left",
    38: "Keep right",            39: "Keep left",
    40: "Roundabout mandatory",  41: "End of no passing",
    42: "End no passing >3.5t",
}

def main():
    print("Creating directories...")
    os.makedirs("checkpoints", exist_ok=True)
    os.makedirs("outputs/onnx", exist_ok=True)
    
    print("Generating randomly initialized model...")
    model = TrafficSignCNN(num_classes=43, use_cbam=True)
    model.eval()
    
    checkpoint_path = "checkpoints/best_model.pth"
    print(f"Saving dummy checkpoint to {checkpoint_path}...")
    torch.save({
        "model_state_dict": model.state_dict(),
        "epoch": 0,
        "train_loss": 0.0,
        "val_loss": 0.0,
        "val_accuracy": 0.0
    }, checkpoint_path)
    
    output = "outputs/onnx/model.onnx"
    print(f"Exporting model to ONNX -> {output}...")
    dummy = torch.randn(1, 3, 48, 48)
    
    torch.onnx.export(
        model, dummy, output,
        export_params=True, opset_version=14,
        do_constant_folding=True,
        input_names=["input"], output_names=["output"],
        dynamic_axes={"input": {0: "batch"}, "output": {0: "batch"}},
    )
    
    meta = {
        "img_size"   : 48,
        "mean"       : [0.3337, 0.3064, 0.3171],
        "std"        : [0.2672, 0.2564, 0.2629],
        "num_classes": 43,
        "class_names": {str(k): v for k, v in CLASS_NAMES.items()},
        "version"    : "1.0.0",
    }
    meta_path = output.replace(".onnx", "_metadata.json")
    print(f"Saving metadata to {meta_path}...")
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)
        
    print("Done! Dummy model and ONNX exported successfully.")

if __name__ == "__main__":
    main()
