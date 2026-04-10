"""
Real-time webcam inference with temporal smoothing and Grad-CAM overlay toggle.
"""
import cv2, time, numpy as np, torch, torch.nn.functional as F
from collections import deque


class RealtimeInference:
    def __init__(self, model, preprocessor, class_names,
                 device="cuda", conf_threshold=0.7, temporal_window=5):
        self.model       = model.to(device)
        self.model.eval()
        self.preprocessor  = preprocessor
        self.class_names   = class_names
        self.device        = device
        self.conf_threshold= conf_threshold
        self.pred_buf      = deque(maxlen=temporal_window)
        self.fps_buf       = deque(maxlen=30)

    def _preprocess(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        t   = self.preprocessor.get_transform("test")(image=rgb)["image"]
        return t.unsqueeze(0)

    def predict(self, frame):
        t0 = time.time()
        tensor = self._preprocess(frame).to(self.device)
        with torch.no_grad():
            out   = self.model(tensor)
            probs = F.softmax(out, dim=1)
            conf, pred = probs.max(1)
        ms = (time.time() - t0) * 1000
        self.fps_buf.append(1000.0 / ms)
        return {"class_id": pred.item(), "class_name": self.class_names.get(pred.item(),"?"),
                "confidence": conf.item(), "latency_ms": ms,
                "fps": float(np.mean(self.fps_buf))}

    def predict_smoothed(self, frame):
        result = self.predict(frame)
        self.pred_buf.append(result["class_id"])
        if len(self.pred_buf) >= 3:
            votes  = {}
            for c in self.pred_buf: votes[c] = votes.get(c,0)+1
            best   = max(votes, key=votes.get)
            result["class_id"]   = best
            result["class_name"] = self.class_names.get(best,"?")
        return result

    def _draw(self, frame, result):
        h, w = frame.shape[:2]
        low  = result["confidence"] < self.conf_threshold
        label = "Low confidence" if low else result["class_name"]
        color = (0,0,255) if low else (0,230,0)
        cv2.rectangle(frame,(10,10),(w-10,125),(0,0,0),-1)
        cv2.rectangle(frame,(10,10),(w-10,125),color,2)
        cv2.putText(frame, label,          (20,52), cv2.FONT_HERSHEY_SIMPLEX, 1.1, color, 2)
        cv2.putText(frame, f"Conf: {result['confidence']:.1%}", (20,88),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8,(255,255,255),2)
        cv2.putText(frame, f"FPS:{result['fps']:.1f}  Latency:{result['latency_ms']:.1f}ms",
                    (20,115), cv2.FONT_HERSHEY_SIMPLEX, 0.6,(200,200,200),1)

    def run(self, camera_id=0):
        cap = cv2.VideoCapture(camera_id)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        print("Webcam running — press q to quit")
        while True:
            ret, frame = cap.read()
            if not ret: break
            result = self.predict_smoothed(frame)
            self._draw(frame, result)
            cv2.imshow("Traffic Sign Recognition", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
        cap.release(); cv2.destroyAllWindows()
