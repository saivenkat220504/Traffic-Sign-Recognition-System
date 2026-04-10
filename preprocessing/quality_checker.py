"""
Automated dataset quality checks: corrupt images, size distribution, class balance.
"""
import numpy as np
import pandas as pd
from PIL import Image
from pathlib import Path


class DataQualityChecker:
    def __init__(self, data_dir):
        self.data_dir = Path(data_dir)
        self.issues   = []

    def run_all(self):
        print("=== Data Quality Check ===")
        corrupt = self._check_corrupt()
        sizes   = self._check_sizes()
        dist    = self._check_balance()
        self._report()
        return {"corrupt": corrupt, "sizes": sizes, "distribution": dist}

    def _check_corrupt(self):
        corrupt = []
        for p in self.data_dir.rglob("*.ppm"):
            try:
                img = Image.open(p)
                img.verify()
                arr = np.array(Image.open(p))
                if arr.std() == 0:
                    corrupt.append((str(p), "zero_variance"))
            except Exception as e:
                corrupt.append((str(p), str(e)))
        self.issues.extend(corrupt)
        print(f"  Corrupt / zero-variance images : {len(corrupt)}")
        return len(corrupt)

    def _check_sizes(self):
        sizes, ratios = [], []
        for p in self.data_dir.rglob("*.ppm"):
            try:
                w, h = Image.open(p).size
                sizes.append((w, h))
                ratios.append(w / h)
            except:
                pass
        if sizes:
            sizes = np.array(sizes)
            print(f"  Min size: {sizes.min(axis=0)}  Max: {sizes.max(axis=0)}  "
                  f"Aspect ratio range: {min(ratios):.2f}–{max(ratios):.2f}")
        return sizes

    def _check_balance(self):
        csv = self.data_dir / "Train.csv"
        if csv.exists():
            df      = pd.read_csv(csv)
            counts  = df["ClassId"].value_counts().sort_index()
            rare    = counts[counts < 200].index.tolist()
            if rare:
                print(f"  ⚠ Classes with <200 samples: {rare}")
            return counts.to_dict()
        return {}

    def _report(self):
        print(f"  Total issues logged: {len(self.issues)}")
        if self.issues:
            types = pd.Series([i[1] for i in self.issues]).value_counts()
            print(types.to_string())
