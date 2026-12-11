"""Jalur CNN (123450051) - Sprint 2: Spatio-Temporal 3D-CNN dengan BatchNorm3d.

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

TARAF_PWM = np.array([0, 32, 64, 96, 128, 160, 192, 224, 255], dtype=np.float32)
TARAF_DUTY = (TARAF_PWM / 255.0) * 100.0


def atur_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


class VideoKipasCNN3D(nn.Module):
    """Spatio-Temporal 3D-CNN: (B, 10, 64, 64) -> (B, 1, 10, 64, 64) -> prediksi duty 0-100% atau 9 kelas."""

    def __init__(self, fitur_2d_dim: int | None = None, num_classes: int = 1) -> None:
        super().__init__()
        self.num_classes = num_classes
        self.proyeksi_2d = (
            nn.Linear(fitur_2d_dim, 10 * 16 * 16)
            if fitur_2d_dim is not None
            else None
        )
        self.conv3d = nn.Sequential(
            nn.Conv3d(1, 16, kernel_size=(3, 3, 3), padding=1, bias=False),
            nn.BatchNorm3d(16),
            nn.ReLU(),
            nn.MaxPool3d(kernel_size=(1, 2, 2)),
            nn.Conv3d(16, 32, kernel_size=(3, 3, 3), padding=1, bias=False),
            nn.BatchNorm3d(32),
            nn.ReLU(),
            nn.MaxPool3d(kernel_size=(2, 2, 2)),
            nn.Conv3d(32, 64, kernel_size=(3, 3, 3), padding=1, bias=False),
            nn.BatchNorm3d(64),
            nn.ReLU(),
            nn.AdaptiveAvgPool3d((1, 1, 1)),
        )
        self.head = nn.Sequential(
            nn.Flatten(),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(32, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if x.ndim == 4:
            v = x.unsqueeze(1)
        elif x.ndim == 2 and self.proyeksi_2d is not None:
            v = self.proyeksi_2d(x).view(x.size(0), 1, 10, 16, 16)
        else:
            raise ValueError(f"Bentuk batch masukan tidak didukung: {tuple(x.shape)}")
        out = self.head(self.conv3d(v))
        return out.squeeze(-1) if self.num_classes == 1 else out


def duty_ke_kelas(y: np.ndarray) -> np.ndarray:
    jarak = np.abs(y[:, None] - TARAF_DUTY[None, :])
    return np.argmin(jarak, axis=1).astype(np.int64)


def latih_dan_prediksi(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    seed: int = 1,
    epochs: int = 10,
    batch_size: int = 16,
    lr: float = 1e-3,
    mode: str = "regresi",
    X_test: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray | None, np.ndarray | None]:
    atur_seed(seed)
    torch.set_num_threads(max(1, os.cpu_count() or 4))

    dim_2d = X_train.shape[1] if X_train.ndim == 2 else None
    mu = float(np.mean(X_train))
    sd = float(np.std(X_train)) + 1e-8
    X_train_norm = (X_train.astype(np.float32) - mu) / sd
    X_val_norm = (X_val.astype(np.float32) - mu) / sd

    is_cls = mode == "klasifikasi"
    num_classes = len(TARAF_DUTY) if is_cls else 1
    model = VideoKipasCNN3D(fitur_2d_dim=dim_2d, num_classes=num_classes)

    y_target = (
        torch.tensor(duty_ke_kelas(y_train), dtype=torch.long)
        if is_cls
        else torch.tensor(y_train, dtype=torch.float32)
    )
    train_loader = DataLoader(
        TensorDataset(torch.tensor(X_train_norm, dtype=torch.float32), y_target),
        batch_size=batch_size,
        shuffle=True,
    )

    criterion = nn.CrossEntropyLoss() if is_cls else nn.L1Loss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    model.train()
    for _ in range(epochs):
        for bx, by in train_loader:
            optimizer.zero_grad()
            out = model(bx)
            loss = criterion(out, by)
            loss.backward()
            optimizer.step()

    model.eval()
    with torch.no_grad():
        val_out = model(torch.tensor(X_val_norm, dtype=torch.float32))
        if is_cls:
            pred_kelas = torch.argmax(val_out, dim=1).numpy()
            pred_val = TARAF_DUTY[pred_kelas]
        else:
            pred_kelas = None
            pred_val = np.clip(val_out.numpy(), 0.0, 100.0)

        pred_test = None
        if X_test is not None:
            X_test_norm = (X_test.astype(np.float32) - mu) / sd
            test_out = model(torch.tensor(X_test_norm, dtype=torch.float32))
            if is_cls:
                pred_test = TARAF_DUTY[torch.argmax(test_out, dim=1).numpy()]
            else:
                pred_test = np.clip(test_out.numpy(), 0.0, 100.0)

    return pred_val.astype(np.float32), pred_test, pred_kelas


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=1, help="Seed acak eksperimen")
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--mode", choices=["regresi", "klasifikasi"], default="regresi")
    parser.add_argument("--final", action="store_true", help="Evaluasi data uji sekali pada sprint akhir")
    parser.add_argument("--perangkat", default="cpu laptop")
    args = parser.parse_args()

    t0 = time.time()
    X_train, y_train, X_val, y_val, X_test, _ = data.muat()
    pred_val, pred_test, _ = latih_dan_prediksi(
        X_train=X_train,
        y_train=y_train,
        X_val=X_val,
        seed=args.seed,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        mode=args.mode,
        X_test=X_test if args.final else None,
    )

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
