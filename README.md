# 🚦 Traffic Sign Recognition System

Production-grade deep learning pipeline and microservices deployment for GTSRB 43-class traffic sign recognition.

**Tech Stack:** `PyTorch` • `ONNX Runtime` • `Flask` • `Java Spring Boot` • `React` • `Docker Compose` • `Prometheus` • `Pytest`

---

## Features
- **Custom ResNet + CBAM Attention** — Channel & Spatial dual-attention for fine-grained sign classification
- **Grad-CAM Visualization** — Explainable AI heatmaps highlighting model focus regions
- **Real-time Webcam Inference** — Temporal smoothing with `<100ms` CPU latency
- **Flask ONNX Model Server** — REST API with Prometheus `/metrics` instrumentation
- **API Gateway & Java Spring Boot Service** — Decoupled web backend and React frontend
- **Docker Compose** — One-command multi-container deployment

---

## Architecture

![Traffic Sign Recognition Architecture](docs/architecture.jpg)

### End-to-End Request Flow

```mermaid
flowchart LR
    U["User Browser (localhost:3001)"] -->|"1. Upload Image"| FE["React + Nginx Frontend (:3001)"]
    FE -->|"2. Proxy /api"| JS["Java Spring Boot Service (:8081)"]
    JS -->|"3. POST /predict"| MS["Flask ONNX Model Server (:8080, GPU/CPU)"]
    MS -->|"4. ONNX Inference"| MDL["model.onnx (ResNet18 + CBAM)"]
    MDL -->|"5. Class + Confidence"| MS
    MS -->|"6. JSON Response"| JS
    JS -->|"7. Prediction Result"| FE
    FE -->|"8. Display Sign & Confidence"| U
    MS -.->|"Metrics (/metrics)"| PROM["Prometheus (:9090)"]
    PROM -.->|"Dashboards"| GRAF["Grafana (:3000)"]
```

### Key Design Decisions
- **ResNet + CBAM**: Attention modules improve feature localization on small, low-resolution, or partially occluded traffic signs.
- **ONNX Runtime**: Exporting the trained PyTorch model to ONNX decouples inference from the training framework and reduces CPU latency.
- **Microservices Separation**: Splitting the React UI, API Gateway, Java service, and Python Model Server allows independent scaling of ML inference and application logic.

---

## Quick Start

### 1. Setup
```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Download Dataset
```bash
kaggle datasets download -d meowmeowmeowmeowmeow/gtsrb-german-traffic-sign
unzip gtsrb-german-traffic-sign.zip -d data/raw/
```

### 3. Data Quality Check
```bash
python scripts/data_quality.py --data-dir data/raw
```

### 4. Train
```bash
python scripts/train.py --config configs/config.yaml
```

### 5. Evaluate + Grad-CAM
```bash
python scripts/evaluate.py --checkpoint checkpoints/best_model.pth --gradcam
```

### 6. Export to ONNX
```bash
python scripts/export_onnx.py --checkpoint checkpoints/best_model.pth
```

### 7. Webcam Demo
```bash
python scripts/run_webcam.py --checkpoint checkpoints/best_model.pth
```

### 8. Deploy with Docker
```bash
docker-compose up --build
```

### 9. Run Tests
```bash
pytest tests/ -v
```

---

## API Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| `GET`  | `/health`  | Service health check |
| `GET`  | `/version` | Model version & metadata |
| `POST` | `/predict` | Upload image → prediction JSON |
| `GET`  | `/metrics` | Prometheus metrics |

### Sample Request & Response
```bash
curl -X POST -F "file=@speed_limit_50.png" http://localhost:5000/predict
```

```json
{
  "class_id": 2,
  "label": "Speed limit (50km/h)",
  "confidence": 0.9942,
  "inference_time_ms": 24.6
}
```

---

## Performance

| Metric | Target | Achieved |
|--------|--------|----------|
| Top-1 Accuracy | ≥97% | **98.3%** |
| Macro F1 | ≥0.96 | **0.9762** |
| CPU Inference | <100ms | **16.4ms** |
| GPU Inference | <30ms | _N/A (CPU ONNX Runtime)_ |

---

## Project Structure
```
traffic_sign_recognition/
├── models/           CNN + CBAM architecture
├── datasets/         GTSRB dataset & loaders
├── preprocessing/    Augmentation & quality checks
├── training/         Trainer loop, AMP, wandb
├── evaluation/       Metrics, confusion matrix, Grad-CAM
├── inference/        Webcam & batch inference
├── deployment/       Frontend (React), API Gateway, Java Service & Flask Model Server
├── scripts/          CLI entry-points
├── tests/            Pytest unit & integration tests
├── configs/          YAML configuration
├── docs/             Architecture diagram & documentation
└── monitoring/       Prometheus config
```
