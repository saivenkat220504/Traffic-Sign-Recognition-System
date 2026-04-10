"""
Comprehensive evaluation: accuracy, per-class F1, confusion matrix, calibration.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import torch
import torch.nn.functional as F
from tqdm import tqdm
from sklearn.metrics import (confusion_matrix, classification_report,
                              precision_recall_fscore_support)


class ModelEvaluator:
    def __init__(self, model, test_loader, class_names, device="cuda",
                 output_dir="./outputs/visualizations"):
        self.model       = model.to(device)
        self.test_loader = test_loader
        self.class_names = class_names
        self.device      = device
        self.out_dir     = output_dir
        import os; os.makedirs(output_dir, exist_ok=True)

    def evaluate(self):
        self.model.eval()
        all_preds, all_labels, all_probs = [], [], []

        with torch.no_grad():
            for imgs, labels in tqdm(self.test_loader, desc="Evaluating"):
                imgs  = imgs.to(self.device)
                out   = self.model(imgs)
                probs = F.softmax(out, dim=1)
                _, p  = out.max(1)
                all_preds.extend(p.cpu().numpy())
                all_labels.extend(labels.numpy())
                all_probs.extend(probs.cpu().numpy())

        metrics = self._calc_metrics(all_labels, all_preds, all_probs)
        self._plot_confusion(all_labels, all_preds)
        self._plot_per_class(all_labels, all_preds)
        self._plot_calibration(all_labels, all_probs)
        return metrics

    def _calc_metrics(self, y_true, y_pred, y_probs):
        acc  = 100 * np.mean(np.array(y_true) == np.array(y_pred))
        p, r, f, s = precision_recall_fscore_support(y_true, y_pred, average=None)
        print(f"✅ Accuracy     : {acc:.2f}%")
        print(f"   Macro Prec   : {p.mean():.4f}")
        print(f"   Macro Recall : {r.mean():.4f}")
        print(f"   Macro F1     : {f.mean():.4f}")
        return dict(accuracy=acc, macro_precision=p.mean(),
                    macro_recall=r.mean(), macro_f1=f.mean(),
                    per_class_precision=p, per_class_recall=r,
                    per_class_f1=f, support=s)

    def _plot_confusion(self, y_true, y_pred):
        cm  = confusion_matrix(y_true, y_pred).astype(float)
        cm /= cm.sum(axis=1, keepdims=True)
        plt.figure(figsize=(20, 18))
        sns.heatmap(cm, cmap="Blues", cbar_kws={"label": "Fraction"})
        plt.title("Confusion Matrix (Normalised)")
        plt.xlabel("Predicted"); plt.ylabel("True")
        plt.tight_layout()
        path = f"{self.out_dir}/confusion_matrix.png"
        plt.savefig(path, dpi=150); plt.close()
        print(f"  Confusion matrix → {path}")

    def _plot_per_class(self, y_true, y_pred):
        p, r, f, _ = precision_recall_fscore_support(y_true, y_pred, average=None)
        x = range(len(p))
        fig, axes = plt.subplots(3, 1, figsize=(16, 12))
        for ax, vals, label, color in zip(
                axes, [p, r, f],
                ["Precision", "Recall", "F1-Score"],
                ["#38bdf8", "#10b981", "#f59e0b"]):
            ax.bar(x, vals, color=color, alpha=0.85)
            ax.set_ylabel(label); ax.grid(axis="y", alpha=0.3)
        axes[2].set_xlabel("Class ID")
        plt.tight_layout()
        path = f"{self.out_dir}/per_class_metrics.png"
        plt.savefig(path, dpi=150); plt.close()
        print(f"  Per-class metrics → {path}")

    def _plot_calibration(self, y_true, y_probs):
        probs   = np.array(y_probs).max(axis=1)
        preds   = np.array(y_probs).argmax(axis=1)
        correct = (preds == np.array(y_true))
        bins    = np.linspace(0, 1, 11)
        accs, confs = [], []
        for lo, hi in zip(bins[:-1], bins[1:]):
            mask = (probs >= lo) & (probs < hi)
            if mask.sum():
                accs.append(correct[mask].mean())
                confs.append(probs[mask].mean())
        plt.figure(figsize=(7, 7))
        plt.plot([0,1],[0,1],"k--", label="Perfect")
        plt.plot(confs, accs, "o-", label="Model", lw=2)
        plt.xlabel("Confidence"); plt.ylabel("Accuracy")
        plt.title("Calibration Curve"); plt.legend(); plt.grid(alpha=0.3)
        path = f"{self.out_dir}/calibration.png"
        plt.tight_layout(); plt.savefig(path, dpi=150); plt.close()
        print(f"  Calibration curve → {path}")
