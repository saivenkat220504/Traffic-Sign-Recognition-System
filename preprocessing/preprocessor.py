"""
Deterministic preprocessing pipeline with heavy training augmentation.
"""
import cv2
import json
import albumentations as A
from albumentations.pytorch import ToTensorV2


GTSRB_MEAN = [0.3403, 0.3121, 0.3214]
GTSRB_STD  = [0.2724, 0.2608, 0.2669]


class GTSRBPreprocessor:
    def __init__(self, img_size=48):
        self.img_size = img_size
        self.mean     = GTSRB_MEAN
        self.std      = GTSRB_STD

    def get_transform(self, mode="train"):
        base = [
            A.LongestMaxSize(max_size=self.img_size),
            A.PadIfNeeded(self.img_size, self.img_size,
                          border_mode=cv2.BORDER_CONSTANT, value=0),
        ]

        if mode == "train":
            aug = [
                A.OneOf([A.CLAHE(clip_limit=4.0), A.Equalize()], p=0.3),
                A.ShiftScaleRotate(shift_limit=0.1, scale_limit=0.15,
                                   rotate_limit=15,
                                   border_mode=cv2.BORDER_CONSTANT, p=0.7),
                A.OneOf([
                    A.RandomBrightnessContrast(0.3, 0.3),
                    A.HueSaturationValue(20, 30, 20),
                ], p=0.5),
                A.OneOf([
                    A.GaussianBlur(blur_limit=(3, 7)),
                    A.MotionBlur(blur_limit=7),
                ], p=0.3),
                A.GaussNoise(var_limit=(10.0, 50.0), p=0.2),
                A.CoarseDropout(max_holes=2, max_height=8,
                                max_width=8, fill_value=0, p=0.3),
            ]
        else:
            aug = []

        tail = [
            A.Normalize(mean=self.mean, std=self.std),
            ToTensorV2(),
        ]
        return A.Compose(base + aug + tail)

    def save_metadata(self, path):
        meta = {"img_size": self.img_size, "mean": self.mean,
                "std": self.std, "version": "1.0"}
        with open(path, "w") as f:
            json.dump(meta, f, indent=2)
        print(f"Preprocessing metadata saved → {path}")
