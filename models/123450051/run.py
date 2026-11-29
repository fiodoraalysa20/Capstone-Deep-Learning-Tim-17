"""Jalur CNN (123450051): Spatio-Temporal 3D-CNN untuk taksiran duty PWM kipas.

Perintah resmi:
    python models/123450051/run.py --seed 1 [--final]
"""
from __future__ import annotations

import argparse
import os
import random
import subprocess
import sys
import time

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from src.protokol import data


def atur_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def validasi_tensor_video(X: np.ndarray, nama: str) -> None:
    if X is None or X.ndim != 4 or X.shape[1:] != (10, 64, 64):
        bentuk = None if X is None else tuple(X.shape)
        raise ValueError(
            f"[ERROR Jalur CNN 123450051] Masukan {nama} memiliki bentuk {bentuk}, "
            f"padahal arsitektur Spatio-Temporal 3D-CNN mewajibkan tensor video (N, 10, 64, 64). "
            f"Fallback sensor 2D/pseudo-video dilarang. Pastikan data primer video Tim 17 sudah tersedia di data/."
        )


class VideoKipasCNN3D(nn.Module):
    """Spatio-Temporal 3D-CNN: (B, 10, 64, 64) -> (B, 1, 10, 64, 64) -> prediksi duty 0-100%."""

    def __init__(self) -> None:
        super().__init__()
        self.conv3d = nn.Sequential(
            nn.Conv3d(1, 16, kernel_size=(3, 3, 3), padding=1),
            nn.ReLU(),
            nn.MaxPool3d(kernel_size=(1, 2, 2)),
            nn.Conv3d(16, 32, kernel_size=(3, 3, 3), padding=1),
            nn.ReLU(),
            nn.MaxPool3d(kernel_size=(2, 2, 2)),
            nn.Conv3d(32, 64, kernel_size=(3, 3, 3), padding=1),
            nn.ReLU(),
            nn.AdaptiveAvgPool3d((1, 1, 1)),
        )
        self.head = nn.Sequential(
            nn.Flatten(),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Linear(32, 1),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if x.ndim != 4 or x.shape[1:] != (10, 64, 64):
            raise ValueError(f"Bentuk batch masukan tidak valid: {tuple(x.shape)}; wajib (B, 10, 64, 64).")
        v = x.unsqueeze(1)  # (B, 1, 10, 64, 64)
        return self.head(self.conv3d(v)).squeeze(-1)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, required=True, help="Seed acak eksperimen")
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--final", action="store_true", help="Evaluasi data uji sekali pada sprint akhir")
    parser.add_argument("--perangkat", default="cpu laptop")
    args = parser.parse_args()

    atur_seed(args.seed)
    t0 = time.time()

    X_train, y_train, X_val, y_val, X_test, _ = data.muat()
    validasi_tensor_video(X_train, "X_train")
    validasi_tensor_video(X_val, "X_val")
    if args.final and X_test is not None:
        validasi_tensor_video(X_test, "X_test")

    # Standardisasi piksel murni dari statistik X_train (mencegah kebocoran data)
    mu = float(np.mean(X_train))
    sd = float(np.std(X_train)) + 1e-8
    X_train_norm = (X_train.astype(np.float32) - mu) / sd
    X_val_norm = (X_val.astype(np.float32) - mu) / sd

    model = VideoKipasCNN3D()
    train_loader = DataLoader(
        TensorDataset(
            torch.tensor(X_train_norm, dtype=torch.float32),
            torch.tensor(y_train, dtype=torch.float32),
        ),
        batch_size=args.batch_size,
        shuffle=True,
    )

    criterion = nn.L1Loss()
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)

    model.train()
    for _ in range(args.epochs):
        for bx, by in train_loader:
            optimizer.zero_grad()
            pred = model(bx)
            loss = criterion(pred, by)
            loss.backward()
            optimizer.step()

    model.eval()
    with torch.no_grad():
        pred_val = model(torch.tensor(X_val_norm, dtype=torch.float32)).numpy()
        pred_test = None
        if args.final and X_test is not None:
            X_test_norm = (X_test.astype(np.float32) - mu) / sd
            pred_test = model(torch.tensor(X_test_norm, dtype=torch.float32)).numpy()

    assert pred_val.shape == y_val.shape, f"Ukuran keluaran {pred_val.shape} != {y_val.shape}"

    durasi = time.time() - t0
    folder_output = os.path.join("results", "123450051")
    os.makedirs(folder_output, exist_ok=True)
    file_pred = os.path.join(folder_output, "pred_val.npy")
    np.save(file_pred, pred_val)

    cmd = [
        sys.executable,
        "-m",
        "src.common.evaluate",
        "--nim",
        "123450051",
        "--model",
        "cnn",
        "--seed",
        str(args.seed),
        "--pred-val",
        file_pred,
        "--durasi",
        f"{durasi:.1f}",
        "--perangkat",
        args.perangkat,
    ]
    if pred_test is not None:
        file_pred_test = os.path.join(folder_output, "pred_test.npy")
        np.save(file_pred_test, pred_test)
        cmd.extend(["--pred-test", file_pred_test])

    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
