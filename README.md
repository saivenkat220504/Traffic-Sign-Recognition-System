# 🚦 Traffic Sign Recognition System

Production-grade deep learning pipeline for GTSRB 43-class traffic sign recognition.

## Features
- **Custom ResNet + CBAM Attention** — Channel & Spatial dual-attention
- **Grad-CAM Visualization** — Explainable AI heatmaps
- **Real-time Webcam Inference** — Temporal smoothing, <100ms CPU latency
- **Flask ONNX Model Server** — REST API with Prometheus monitoring
- **Java Spring Boot** — Web interface & API gateway
- **Docker Compose** — One-command deployment

## Architecture

![Traffic Sign Recognition Architecture](docs/architecture.jpg)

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

### 9. Test
```bash
pytest tests/ -v
```

---

## API Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| GET  | `/health`  | Service health |
| GET  | `/version` | Model version info |
| POST | `/predict` | Upload image → prediction JSON |
| GET  | `/metrics` | Prometheus metrics |

---

## Performance Targets

| Metric | Target |
|--------|--------|
| Top-1 Accuracy | ≥97% |
| Macro F1 | ≥0.96 |
| CPU Inference | <100ms |
| GPU Inference | <30ms |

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
├── deployment/       Flask API + Java Spring Boot
├── scripts/          CLI entry-points
├── tests/            Pytest unit & integration tests
├── configs/          YAML configuration
└── monitoring/       Prometheus config
```
