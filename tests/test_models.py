"""Unit tests for model architectures and attention modules."""
import sys; sys.path.insert(0, ".")
import pytest, torch
from models.cnn_architecture import TrafficSignCNN, CBAM, ChannelAttention, SpatialAttention


def test_channel_attention_shape():
    ca = ChannelAttention(64)
    x  = torch.randn(2, 64, 8, 8)
    assert ca(x).shape == (2, 64, 1, 1)

def test_spatial_attention_shape():
    sa = SpatialAttention()
    x  = torch.randn(2, 64, 8, 8)
    assert sa(x).shape == (2, 1, 8, 8)

def test_cbam_preserves_shape():
    cbam = CBAM(128)
    x    = torch.randn(2, 128, 6, 6)
    out  = cbam(x)
    assert out.shape == x.shape

def test_model_output_shape():
    model = TrafficSignCNN(num_classes=43, use_cbam=True)
    x     = torch.randn(4, 3, 48, 48)
    out   = model(x)
    assert out.shape == (4, 43), f"Expected (4,43) got {out.shape}"

def test_model_no_cbam():
    model = TrafficSignCNN(num_classes=43, use_cbam=False)
    x     = torch.randn(2, 3, 48, 48)
    assert model(x).shape == (2, 43)

def test_gradcam_hooks():
    model = TrafficSignCNN(num_classes=43, use_cbam=True)
    model.eval()
    x   = torch.randn(1, 3, 48, 48, requires_grad=True)
    out = model(x)
    out[0, 0].backward()
    assert model.get_activations() is not None
    assert model.get_activations_gradient() is not None

def test_param_count():
    model = TrafficSignCNN(num_classes=43, use_cbam=True)
    total = sum(p.numel() for p in model.parameters())
    assert total > 1_000_000, "Suspiciously few params"
