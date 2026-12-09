"""Arsitektur VideoKipasRNN (NIM 123450106, jalur RNN).

Model spatiotemporal per-frame CNN2D (bobot bersama antar-bingkai) diikuti
lapisan berulang (GRU atau LSTM) atas urutan 10 frame (10 fps), dengan opsi
masukan kanal tunggal (grayscale) maupun 2 kanal (grayscale + beda-bingkai t-(t-1))
serta kepala regresi (% duty) atau klasifikasi 9 taraf duty.
"""
from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn

DUTY_LEVELS: tuple[int, ...] = (0, 32, 64, 96, 128, 160, 192, 224, 255)
DUTY_PERSEN: tuple[float, ...] = tuple(d / 255.0 * 100.0 for d in DUTY_LEVELS)


def y_ke_kelas(y_persen: np.ndarray) -> np.ndarray:
    """Petakan target % duty kontinu ke indeks kelas terdekat (0..8)."""
    pusat = np.asarray(DUTY_PERSEN, dtype=np.float64)[None, :]
    jarak = np.abs(np.asarray(y_persen, dtype=np.float64).reshape(-1, 1) - pusat)
    return jarak.argmin(axis=1).astype(np.int64)


def kelas_ke_persen(indeks_kelas: np.ndarray) -> np.ndarray:
    """Petakan indeks kelas (0..8) kembali ke nilai % duty."""
    pusat = np.asarray(DUTY_PERSEN, dtype=np.float32)
    return pusat[np.asarray(indeks_kelas, dtype=np.int64)]


class VideoKipasRNN(nn.Module):
    """Spatio-Temporal CNN2D + RNN (GRU/LSTM) untuk urutan video 10 frame (B, 10, 64, 64)."""

    def __init__(
        self,
        input_mode: str = "diff",
        rnn_type: str = "gru",
        hidden_dim: int = 64,
        dropout: float = 0.2,
        num_classes: int = 1,
    ) -> None:
        super().__init__()
        if input_mode not in ("raw", "diff"):
            raise ValueError(f"input_mode tidak dikenal: {input_mode}")
        if rnn_type not in ("gru", "lstm"):
            raise ValueError(f"rnn_type tidak dikenal: {rnn_type}")

        self.input_mode = input_mode
        self.rnn_type = rnn_type
        self.hidden_dim = hidden_dim
        self.num_classes = num_classes

        in_ch = 2 if input_mode == "diff" else 1
        self.cnn = nn.Sequential(
            nn.Conv2d(in_ch, 16, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(16),
            nn.ReLU(),
            nn.MaxPool2d(2, 2),
            nn.Conv2d(16, 32, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d(2, 2),
            nn.Conv2d(32, 64, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d((2, 2)),
            nn.Flatten(),
            nn.Linear(256, 64),
            nn.LayerNorm(64),
            nn.ReLU(),
        )
        rnn_cls = nn.GRU if rnn_type == "gru" else nn.LSTM
        self.rnn = rnn_cls(
            input_size=64,
            hidden_size=hidden_dim,
            num_layers=1,
            batch_first=True,
        )
        self.head = nn.Sequential(
            nn.Linear(hidden_dim, 32),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(32, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if x.ndim != 4:
            raise ValueError(
                f"VideoKipasRNN hanya menerima tensor video 4D (B, T, H, W), diterima {tuple(x.shape)}"
            )
        bsz, n_frames, height, width = x.shape
        if self.input_mode == "diff":
            diff = torch.zeros_like(x)
            diff[:, 1:] = x[:, 1:] - x[:, :-1]
            x_frames = torch.stack([x, diff], dim=2).reshape(bsz * n_frames, 2, height, width)
        else:
            x_frames = x.reshape(bsz * n_frames, 1, height, width)

        feat = self.cnn(x_frames).reshape(bsz, n_frames, -1)
        out, _ = self.rnn(feat)
        logits = self.head(out[:, -1, :])
        return logits.squeeze(-1) if self.num_classes == 1 else logits
