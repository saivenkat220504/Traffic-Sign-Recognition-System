"""
Traffic Sign CNN with CBAM Attention Module
Full ResNet-style backbone with Channel + Spatial attention.
"""
import torch
import torch.nn as nn
import torch.nn.functional as F


# ──────────────────────────────────────────────
# CBAM: Convolutional Block Attention Module
# ──────────────────────────────────────────────
class ChannelAttention(nn.Module):
    """Squeeze-and-Excitation style channel attention."""
    def __init__(self, in_channels, reduction=16):
        super().__init__()
        self.avg_pool = nn.AdaptiveAvgPool2d(1)
        self.max_pool = nn.AdaptiveMaxPool2d(1)
        mid = max(1, in_channels // reduction)
        self.fc = nn.Sequential(
            nn.Conv2d(in_channels, mid, 1, bias=False),
            nn.ReLU(),
            nn.Conv2d(mid, in_channels, 1, bias=False),
        )
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        avg_out = self.fc(self.avg_pool(x))
        max_out = self.fc(self.max_pool(x))
        return self.sigmoid(avg_out + max_out)


class SpatialAttention(nn.Module):
    """Spatial attention using avg+max pooling across channels."""
    def __init__(self, kernel_size=7):
        super().__init__()
        pad = kernel_size // 2
        self.conv = nn.Conv2d(2, 1, kernel_size, padding=pad, bias=False)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        avg_out = torch.mean(x, dim=1, keepdim=True)
        max_out, _ = torch.max(x, dim=1, keepdim=True)
        cat = torch.cat([avg_out, max_out], dim=1)
        return self.sigmoid(self.conv(cat))


class CBAM(nn.Module):
    """Full CBAM: channel attention then spatial attention."""
    def __init__(self, in_channels, reduction=16, spatial_kernel=7):
        super().__init__()
        self.channel_att = ChannelAttention(in_channels, reduction)
        self.spatial_att = SpatialAttention(spatial_kernel)

    def forward(self, x):
        x = x * self.channel_att(x)
        x = x * self.spatial_att(x)
        return x


# ──────────────────────────────────────────────
# Residual Block with optional CBAM
# ──────────────────────────────────────────────
class ResidualBlock(nn.Module):
    def __init__(self, in_ch, out_ch, stride=1, dropout=0.2, use_cbam=True):
        super().__init__()
        self.conv1 = nn.Conv2d(in_ch, out_ch, 3, stride, 1, bias=False)
        self.bn1   = nn.BatchNorm2d(out_ch)
        self.conv2 = nn.Conv2d(out_ch, out_ch, 3, 1, 1, bias=False)
        self.bn2   = nn.BatchNorm2d(out_ch)
        self.drop  = nn.Dropout2d(dropout)
        self.cbam  = CBAM(out_ch) if use_cbam else nn.Identity()

        self.shortcut = nn.Sequential()
        if stride != 1 or in_ch != out_ch:
            self.shortcut = nn.Sequential(
                nn.Conv2d(in_ch, out_ch, 1, stride, bias=False),
                nn.BatchNorm2d(out_ch),
            )

    def forward(self, x):
        out = F.relu(self.bn1(self.conv1(x)))
        out = self.drop(out)
        out = self.bn2(self.conv2(out))
        out = self.cbam(out)
        out = out + self.shortcut(x)
        return F.relu(out)


# ──────────────────────────────────────────────
# Full Model
# ──────────────────────────────────────────────
class TrafficSignCNN(nn.Module):
    """
    ResNet-style CNN for 43-class GTSRB traffic sign recognition.
    Supports CBAM attention and gradient hooks for Grad-CAM.
    """
    def __init__(self, num_classes=43, dropout=0.3, use_cbam=True):
        super().__init__()
        self.use_cbam = use_cbam

        # Stem
        self.stem = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1, bias=False),
            nn.BatchNorm2d(32),
            nn.ReLU(),
        )

        # Backbone
        self.layer1 = self._make_layer(32,  64,  2, stride=1, dropout=dropout, use_cbam=use_cbam)
        self.layer2 = self._make_layer(64,  128, 2, stride=2, dropout=dropout, use_cbam=use_cbam)
        self.layer3 = self._make_layer(128, 256, 2, stride=2, dropout=dropout, use_cbam=use_cbam)
        self.layer4 = self._make_layer(256, 512, 2, stride=2, dropout=dropout, use_cbam=use_cbam)

        self.gap = nn.AdaptiveAvgPool2d(1)

        self.classifier = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(512, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(dropout / 2),
            nn.Linear(256, num_classes),
        )

        # Grad-CAM hooks storage
        self._gradients  = None
        self._activations = None
        self.layer4[-1].conv2.register_forward_hook(self._save_activation)
        self.layer4[-1].conv2.register_full_backward_hook(self._save_gradient)

        self._init_weights()

    # ── Grad-CAM hooks ──────────────────────
    def _save_activation(self, module, inp, out):
        self._activations = out.detach()

    def _save_gradient(self, module, grad_in, grad_out):
        self._gradients = grad_out[0].detach()

    def get_activations_gradient(self):
        return self._gradients

    def get_activations(self):
        return self._activations

    # ── Build layer ─────────────────────────
    def _make_layer(self, in_ch, out_ch, n_blocks, stride, dropout, use_cbam):
        blocks = [ResidualBlock(in_ch, out_ch, stride, dropout, use_cbam)]
        for _ in range(1, n_blocks):
            blocks.append(ResidualBlock(out_ch, out_ch, 1, dropout, use_cbam))
        return nn.Sequential(*blocks)

    def _init_weights(self):
        for m in self.modules():
            if isinstance(m, nn.Conv2d):
                nn.init.kaiming_normal_(m.weight, nonlinearity="relu")
            elif isinstance(m, nn.BatchNorm2d):
                nn.init.constant_(m.weight, 1)
                nn.init.constant_(m.bias, 0)
            elif isinstance(m, nn.Linear):
                nn.init.normal_(m.weight, 0, 0.01)
                nn.init.constant_(m.bias, 0)

    def forward(self, x):
        x = self.stem(x)
        x = self.layer1(x)
        x = self.layer2(x)
        x = self.layer3(x)
        x = self.layer4(x)
        x = self.gap(x)
        x = x.view(x.size(0), -1)
        return self.classifier(x)


if __name__ == "__main__":
    model = TrafficSignCNN(num_classes=43, use_cbam=True)
    dummy = torch.randn(2, 3, 48, 48)
    out   = model(dummy)
    total = sum(p.numel() for p in model.parameters())
    print(f"Output shape : {out.shape}")
    print(f"Total params : {total:,}")
