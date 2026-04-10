"""
Grad-CAM visualization for explainable AI.
"""
import cv2, numpy as np, torch, torch.nn.functional as F
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


class GradCAM:
    def __init__(self, model, device="cuda"):
        self.model  = model.to(device)
        self.device = device
        self.model.eval()

    def generate(self, tensor, target_class=None):
        """Return (heatmap_np, predicted_class, confidence)."""
        tensor = tensor.to(self.device)
        out    = self.model(tensor)
        if target_class is None:
            target_class = out.argmax(dim=1).item()

        self.model.zero_grad()
        out[0, target_class].backward()

        grads  = self.model.get_activations_gradient()   # (1,C,H,W)
        acts   = self.model.get_activations()             # (1,C,H,W)

        weights = grads.mean(dim=[2, 3], keepdim=True)
        cam     = (weights * acts).sum(dim=1).squeeze()
        cam     = F.relu(torch.tensor(cam)).numpy()
        cam     = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)

        probs      = F.softmax(out, dim=1)
        confidence = probs[0, target_class].item()
        return cam, target_class, confidence

    def visualize(self, original_rgb, tensor, class_names, save_path=None):
        cam, cls_id, conf = self.generate(tensor)

        h, w = original_rgb.shape[:2]
        heatmap = cv2.resize(cam, (w, h))
        heatmap_colored = cv2.applyColorMap(
            np.uint8(255 * heatmap), cv2.COLORMAP_JET)
        heatmap_colored = cv2.cvtColor(heatmap_colored, cv2.COLOR_BGR2RGB)
        overlay = np.uint8(heatmap_colored * 0.4 + original_rgb * 0.6)

        fig, axes = plt.subplots(1, 3, figsize=(15, 5))
        axes[0].imshow(original_rgb); axes[0].set_title("Original");     axes[0].axis("off")
        axes[1].imshow(heatmap, cmap="jet"); axes[1].set_title("Grad-CAM"); axes[1].axis("off")
        axes[2].imshow(overlay)
        axes[2].set_title(f"{class_names.get(cls_id, cls_id)}\nConf: {conf:.1%}")
        axes[2].axis("off")
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches="tight")
        plt.close()
        return cam, cls_id, conf


def run_gradcam_on_failures(model, test_loader, class_names,
                             out_dir="./outputs/visualizations/gradcam",
                             max_samples=10, device="cuda"):
    import os; os.makedirs(out_dir, exist_ok=True)
    gradcam   = GradCAM(model, device)
    mean = np.array([0.3403, 0.3121, 0.3214]).reshape(3,1,1)
    std  = np.array([0.2724, 0.2608, 0.2669]).reshape(3,1,1)
    saved = 0

    model.eval()
    with torch.no_grad():
        for imgs, labels in test_loader:
            out  = model(imgs.to(device))
            _, p = out.max(1)
            for i in range(imgs.size(0)):
                if p[i].item() != labels[i].item() and saved < max_samples:
                    t = imgs[i:i+1]
                    orig = np.clip((t.squeeze().numpy() * std + mean).transpose(1,2,0)*255,
                                   0, 255).astype(np.uint8)
                    path = f"{out_dir}/fail_{saved+1}_true{labels[i]}_pred{p[i]}.png"
                    gradcam.visualize(orig, t, class_names, save_path=path)
                    saved += 1
            if saved >= max_samples:
                break
    print(f"Grad-CAM failure cases saved: {saved}")
