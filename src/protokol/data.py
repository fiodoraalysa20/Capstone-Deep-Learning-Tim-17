
"""Pemuat data kasus kipas."""
from __future__ import annotations

import numpy as np
from src.common import manifest

TUGAS = "regresi"


def muat():
    manifest.baca()
    folder = manifest.AKAR / "data" / "processed"

    X = np.load(folder / "fitur_video_ml.npy")
    y_pwm = np.load(folder / "y_video.npy")
    y = y_pwm.astype(np.float32) / 255.0 * 100.0

    bagian = np.load(folder / "split_video.npz")
    tr = bagian["train_idx"]
    va = bagian["val_idx"]
    te = bagian["test_idx"]

    ulangan = np.load(folder / "ulangan_video.npy")

    if len(X) != len(y):
        raise ValueError("Jumlah fitur dan label tidak sama.")

    if len(np.unique(np.concatenate([tr, va, te]))) != len(X):
        raise ValueError("Indeks split tidak lengkap atau tumpang tindih.")

    grup_tr = set(ulangan[tr])
    grup_va = set(ulangan[va])
    grup_te = set(ulangan[te])

    if grup_tr & grup_va or grup_tr & grup_te or grup_va & grup_te:
        raise ValueError("Kebocoran ulangan antarsplit.")

    return X[tr], y[tr], X[va], y[va], X[te], y[te]
