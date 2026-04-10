"""
GTSRB PyTorch Dataset with full class-name mapping.
"""
import cv2
import pandas as pd
import torch
from pathlib import Path
from torch.utils.data import Dataset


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


class GTSRBDataset(Dataset):
    def __init__(self, csv_file, root_dir, transform=None):
        self.df        = pd.read_csv(csv_file)
        self.root_dir  = Path(root_dir)
        self.transform = transform
        self.class_names = CLASS_NAMES

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row       = self.df.iloc[idx]
        img_path  = self.root_dir / row["Path"]
        image     = cv2.imread(str(img_path))
        image     = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        label     = int(row["ClassId"])

        if self.transform:
            image = self.transform(image=image)["image"]
        return image, label
