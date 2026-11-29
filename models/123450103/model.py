"""Arsitektur Transfer Learning untuk estimasi duty PWM kipas dari urutan 10 frame (10 fps).

Mendukung tiga backbone pretrained ImageNet dengan interface masukan (B, 10, 64, 64) yang seragam:
- resnet18
- mobilenet_v3_large
- efficientnet_b0

Alur model:
1. Konversi 10 frame grayscale (B, 10, 64, 64) -> (B * 10, 3, img_size, img_size).
2. Ekstraksi fitur spasial per frame menggunakan backbone pralatih ImageNet -> sekuens (B, 10, D).
3. Pemodelan temporal (Temporal Conv1D ringan atau rata-rata temporal untuk pembanding) -> (B, H).
4. Kepala regresi (linear atau MLP + Dropout) -> prediksi skalar % duty (B,).
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision.models import (
    EfficientNet_B0_Weights,
    MobileNet_V3_Large_Weights,
    ResNet18_Weights,
    efficientnet_b0,
    mobilenet_v3_large,
    resnet18,
)

KANDIDAT_BACKBONE = ("resnet18", "mobilenet_v3_large", "efficientnet_b0")


@dataclass(frozen=True)
class BackboneSpec:
    builder: Callable
    weights: object
    head_attr: str
    feature_dim: int
    partial_unfreeze: Callable[[nn.Module], list[nn.Module]]


BACKBONE_SPECS: dict[str, BackboneSpec] = {
    "resnet18": BackboneSpec(
        builder=resnet18,
        weights=ResNet18_Weights.IMAGENET1K_V1,
        head_attr="fc",
        feature_dim=512,
        partial_unfreeze=lambda m: [m.layer4],
    ),
    "mobilenet_v3_large": BackboneSpec(
        builder=mobilenet_v3_large,
        weights=MobileNet_V3_Large_Weights.IMAGENET1K_V1,
        head_attr="classifier",
        feature_dim=960,
        partial_unfreeze=lambda m: [m.features[-3:]],
    ),
    "efficientnet_b0": BackboneSpec(
        builder=efficientnet_b0,
        weights=EfficientNet_B0_Weights.IMAGENET1K_V1,
        head_attr="classifier",
        feature_dim=1280,
        partial_unfreeze=lambda m: [m.features[-2:]],
    ),
}


def _atur_mode_backbone(
    backbone: nn.Module, spec: BackboneSpec, train_mode: str
) -> list[nn.Module]:
    """Atur parameter requires_grad dan momentum BatchNorm sesuai mode latih."""
    for p in backbone.parameters():
        p.requires_grad = False

    if train_mode == "frozen":
        return []
    if train_mode != "partial":
        raise ValueError(f"train_mode tidak dikenal: {train_mode} (pilih 'frozen' atau 'partial')")

    unfrozen = spec.partial_unfreeze(backbone)
    for mod in unfrozen:
        for p in mod.parameters():
            p.requires_grad = True
        # Momentum 0.1 (bawaan PyTorch) agar statistik BatchNorm pada blok fine-tuned
        # dapat beradaptasi ke data meja dalam jumlah step latih yang terbatas.
        for sub in mod.modules():
            if isinstance(sub, nn.BatchNorm2d):
                sub.momentum = 0.1
    return unfrozen


def _buat_head(feature_dim: int, head_type: str, dropout: float) -> nn.Module:
    if head_type == "linear":
        return nn.Linear(feature_dim, 1)
    if head_type == "mlp":
        return nn.Sequential(
            nn.Linear(feature_dim, 128),
            nn.ReLU(),
            nn.Dropout(p=dropout),
            nn.Linear(128, 1),
        )
    raise ValueError(f"head_type tidak dikenal: {head_type} (pilih 'linear' atau 'mlp')")


class TemporalAvgPool(nn.Module):
    """Agregasi temporal rata-rata atas urutan fitur (B, T, D) -> (B, D)."""

    def forward(self, seq_fitur: torch.Tensor) -> torch.Tensor:
        return seq_fitur.mean(dim=1)


class TemporalConv1D(nn.Module):
    """Modul temporal Conv1D ringan atas urutan fitur (B, T, D) -> (B, temporal_dim)."""

    def __init__(self, feature_dim: int, temporal_dim: int = 128) -> None:
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv1d(feature_dim, temporal_dim, kernel_size=3, padding=1),
            nn.BatchNorm1d(temporal_dim),
            nn.ReLU(),
            nn.Conv1d(temporal_dim, temporal_dim, kernel_size=3, padding=1),
            nn.BatchNorm1d(temporal_dim),
            nn.ReLU(),
        )

    def forward(self, seq_fitur: torch.Tensor) -> torch.Tensor:
        # seq_fitur: (B, T, D) -> (B, D, T) -> (B, temporal_dim, T) -> (B, temporal_dim)
        x = self.conv(seq_fitur.transpose(1, 2))
        return x.mean(dim=-1)


class VideoKipasTL(nn.Module):
    """Model Transfer Learning untuk urutan 10 frame video kipas (B, 10, 64, 64)."""

    def __init__(
        self,
        backbone_name: str = "resnet18",
        train_mode: str = "frozen",
        temporal_type: str = "conv1d",
        temporal_dim: int = 128,
        head_type: str = "mlp",
        img_size: int = 128,
        dropout: float = 0.2,
    ) -> None:
        super().__init__()
        if backbone_name not in BACKBONE_SPECS:
            raise ValueError(
                f"Backbone '{backbone_name}' tidak didukung. Pilih dari {KANDIDAT_BACKBONE}."
            )
        self.backbone_name = backbone_name
        self.train_mode = train_mode
        self.temporal_type = temporal_type
        self.temporal_dim = temporal_dim
        self.head_type = head_type
        self.img_size = img_size

        spec = BACKBONE_SPECS[backbone_name]
        backbone = spec.builder(weights=spec.weights)
        setattr(backbone, spec.head_attr, nn.Identity())

        self.backbone = backbone
        self.unfrozen_modules = _atur_mode_backbone(self.backbone, spec, train_mode)

        if temporal_type == "conv1d":
            self.temporal: nn.Module = TemporalConv1D(spec.feature_dim, temporal_dim=temporal_dim)
            head_in_dim = temporal_dim
        elif temporal_type == "avg":
            self.temporal = TemporalAvgPool()
            head_in_dim = spec.feature_dim
        else:
            raise ValueError(f"temporal_type tidak dikenal: {temporal_type} (pilih 'conv1d' atau 'avg')")

        self.head = _buat_head(head_in_dim, head_type, dropout)

    def train(self, mode: bool = True) -> "VideoKipasTL":
        super().train(mode)
        # Pertahankan modul backbone yang dibekukan tetap pada mode eval() agar
        # running mean/var BatchNorm pralatih ImageNet tidak tergeser saat training.
        self.backbone.eval()
        if self.train_mode == "partial":
            for mod in self.unfrozen_modules:
                mod.train(mode)
        return self

    def ekstrak_sekuens_fitur(self, x: torch.Tensor) -> torch.Tensor:
        """Ekstrak sekuens fitur per frame (B, T, D) tanpa agregasi temporal."""
        if x.ndim != 4:
            raise ValueError(
                f"Masukan harus berbentuk 4D (B, T, H, W), diterima {tuple(x.shape)}."
            )
        bsz, n_frames, height, width = x.shape
        frames = x.reshape(bsz * n_frames, 1, height, width)
        if height != self.img_size or width != self.img_size:
            frames = F.interpolate(
                frames,
                size=(self.img_size, self.img_size),
                mode="bilinear",
                align_corners=False,
            )
        frames = frames.repeat(1, 3, 1, 1)

        fitur = self.backbone(frames)
        return fitur.view(bsz, n_frames, -1)

    def prediksi_dari_sekuens(self, seq_fitur: torch.Tensor) -> torch.Tensor:
        """Jalankan modul temporal lalu regression head pada sekuens fitur (B, T, D)."""
        return self.head(self.temporal(seq_fitur)).squeeze(-1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.prediksi_dari_sekuens(self.ekstrak_sekuens_fitur(x))


def buat_model(
    backbone: str = "resnet18",
    train_mode: str = "frozen",
    temporal_type: str = "conv1d",
    temporal_dim: int = 128,
    head_type: str = "mlp",
    img_size: int = 128,
    dropout: float = 0.2,
) -> VideoKipasTL:
    return VideoKipasTL(
        backbone_name=backbone,
        train_mode=train_mode,
        temporal_type=temporal_type,
        temporal_dim=temporal_dim,
        head_type=head_type,
        img_size=img_size,
        dropout=dropout,
    )
