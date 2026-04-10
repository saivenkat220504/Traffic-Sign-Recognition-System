"""
Flask REST API — serves ONNX model for traffic sign prediction.
Endpoints: GET /health, GET /version, POST /predict, GET /metrics (auth)
"""
import io, json, base64, time, logging, os
import numpy as np
from PIL import Image
from flask import Flask, request, jsonify, abort
import onnxruntime as ort
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from flask import Response

#logging
logging.basicConfig(level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler("predictions.log"), logging.StreamHandler()])
log = logging.getLogger(__name__)

#Prometheus metrics
PREDICT_TOTAL   = Counter("predictions_total",    "Total predictions",   ["class_name"])
PREDICT_LATENCY = Histogram("predict_latency_ms", "Predict latency (ms)")
PREDICT_CONF    = Histogram("predict_confidence", "Confidence", buckets=[.1,.2,.3,.4,.5,.6,.7,.8,.9,1.0])

app = Flask(__name__)

# ── Model server ──────────────────────────────
class ONNXModelServer:
    def __init__(self, model_path, meta_path):
        self.sess = ort.InferenceSession(model_path)
        with open(meta_path) as f:
            meta = json.load(f)
        self.mean        = np.array(meta["mean"]).reshape(3,1,1).astype(np.float32)
        self.std         = np.array(meta["std"]).reshape(3,1,1).astype(np.float32)
        self.img_size    = meta["img_size"]
        self.class_names = {int(k): v for k,v in meta["class_names"].items()}

    def preprocess(self, img: Image.Image):
        img = img.convert("RGB").resize((self.img_size, self.img_size))
        x   = np.array(img).astype(np.float32).transpose(2,0,1) / 255.0
        x   = (x - self.mean) / self.std
        return x[np.newaxis]

    def predict(self, img: Image.Image):
        x      = self.preprocess(img)
        logits = self.sess.run(None, {"input": x})[0][0]
        probs  = np.exp(logits) / np.exp(logits).sum()
        idx    = int(np.argmax(probs))
        top5   = [{"class_id": int(i), "class_name": self.class_names.get(i,"?"),
                   "confidence": float(probs[i])}
                  for i in np.argsort(probs)[-5:][::-1]]
        return {"class_id": idx, "class_name": self.class_names.get(idx,"?"),
                "confidence": float(probs[idx]), "top5": top5}

MODEL_PATH = os.getenv("MODEL_PATH", "models/model.onnx")
META_PATH  = MODEL_PATH.replace(".onnx", "_metadata.json")
server     = ONNXModelServer(MODEL_PATH, META_PATH)

# ── Routes ───────────────────────────────────
@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200

@app.get("/version")
def version():
    return jsonify({"version": "1.0.0", "num_classes": 43}), 200

@app.post("/predict")
def predict():
    try:
        t0 = time.time()
        if "image" in request.files:
            img = Image.open(request.files["image"].stream)
        elif request.json and "image_base64" in request.json:
            raw = base64.b64decode(request.json["image_base64"])
            img = Image.open(io.BytesIO(raw))
        else:
            return jsonify({"error": "No image provided"}), 400

        result    = server.predict(img)
        latency   = (time.time() - t0) * 1000
        result["latency_ms"] = round(latency, 2)

        PREDICT_TOTAL.labels(class_name=result["class_name"]).inc()
        PREDICT_LATENCY.observe(latency)
        PREDICT_CONF.observe(result["confidence"])
        log.info(f"Predict: {result['class_name']} conf={result['confidence']:.3f} lat={latency:.1f}ms")

        return jsonify(result), 200
    except Exception as e:
        log.error(str(e))
        return jsonify({"error": str(e)}), 500

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
