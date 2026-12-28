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

<img src="docs/architecture.jpg" width="700" alt="Traffic Sign Recognition Architecture" />

### End-to-End Request Flow

```mermaid
flowchart LR
    U["1. User (:3001)"]:::blue --> FE["2. React + Nginx"]:::teal --> JS["3. Java Service (:8081)"]:::orange --> MS["4. ONNX Server (:8080, GPU/CPU)"]:::purple --> RES["5. Sign + Confidence"]:::green
    MS -.-> MON["Prometheus (:9090) → Grafana (:3000)"]:::gray

    classDef blue fill:#dbeafe,stroke:#2563eb,color:#1e3a8a,stroke-width:2px
    classDef teal fill:#ccfbf1,stroke:#0d9488,color:#134e4a,stroke-width:2px
    classDef orange fill:#ffedd5,stroke:#ea580c,color:#7c2d12,stroke-width:2px
    classDef purple fill:#f3e8ff,stroke:#9333ea,color:#581c87,stroke-width:2px
    classDef green fill:#dcfce7,stroke:#16a34a,color:#14532d,stroke-width:2px
    classDef gray fill:#f1f5f9,stroke:#64748b,color:#1e293b,stroke-width:1.5px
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
docker-compose up --build -d
```
- **Frontend**: `http://localhost:3001`
- **Model Server**: `http://localhost:8080`
- **Java Service**: `http://localhost:8081`
- **Prometheus**: `http://localhost:9090`
- **Grafana**: `http://localhost:3000`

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
curl -X POST -F "image=@speed_limit_50.png" http://localhost:8080/predict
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
| GPU Inference | <30ms | **267.84ms** *(GTX 1650, end-to-end)* |

---

## UI Preview

### Overview
<img src="docs/ui_overview.jpg" width="700" alt="TrafficAI Overview" />

### System Dashboard
<img src="docs/ui_dashboard.jpg" width="700" alt="TrafficAI System Dashboard" />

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
