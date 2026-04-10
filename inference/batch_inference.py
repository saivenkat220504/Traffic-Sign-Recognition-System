"""
Batch/video inference pipeline.
"""
import cv2, torch, torch.nn.functional as F, numpy as np
from tqdm import tqdm


class BatchInference:
    def __init__(self, model, preprocessor, class_names, device="cuda", batch_size=16):
        self.model        = model.to(device)
        self.model.eval()
        self.preprocessor = preprocessor
        self.class_names  = class_names
        self.device       = device
        self.batch_size   = batch_size

    def predict_batch(self, frames):
        tf  = self.preprocessor.get_transform("test")
        tensors = [tf(image=cv2.cvtColor(f, cv2.COLOR_BGR2RGB))["image"] for f in frames]
        batch   = torch.stack(tensors).to(self.device)
        with torch.no_grad():
            probs = F.softmax(self.model(batch), dim=1)
            confs, preds = probs.max(1)
        return [{"class_id": p.item(), "class_name": self.class_names.get(p.item(),"?"),
                 "confidence": c.item()} for p, c in zip(preds, confs)]

    def process_video(self, in_path, out_path):
        cap  = cv2.VideoCapture(in_path)
        fps  = int(cap.get(cv2.CAP_PROP_FPS)) or 30
        w, h = int(cap.get(3)), int(cap.get(4))
        total= int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        out  = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w,h))

        buf, pbar = [], tqdm(total=total, desc="Processing video")
        while True:
            ret, frame = cap.read()
            if not ret and not buf: break
            if ret: buf.append(frame)
            if len(buf) == self.batch_size or (not ret and buf):
                results = self.predict_batch(buf)
                for f, r in zip(buf, results):
                    label = f"{r['class_name']} ({r['confidence']:.0%})"
                    cv2.putText(f, label, (10, 40), cv2.FONT_HERSHEY_SIMPLEX,
                                1.0, (0,230,0), 2)
                    out.write(f)
                pbar.update(len(buf)); buf = []
            if not ret: break
        cap.release(); out.release(); pbar.close()
        print(f"Saved → {out_path}")
