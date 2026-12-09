"""Utilitas bersama pelatihan, evaluasi rinci (S0/S1 & per taraf), dan baseline non-DL (123450106)."""
from __future__ import annotations

import copy
import os
import random
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

from src.common.evaluate import akurasi, macro_f1, metrik_regresi
from src.protokol import data

from model import DUTY_LEVELS, VideoKipasRNN, kelas_ke_persen, y_ke_kelas


def atur_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(min(4, max(1, os.cpu_count() or 4)))


def validasi_video_4d(X: np.ndarray, nama: str) -> None:
    bentuk = (data.PANJANG_URUTAN, data.UKURAN_CROP[0], data.UKURAN_CROP[1])
    if X.ndim != 4 or tuple(X.shape[1:]) != bentuk:
        raise SystemExit(
            f"[ERROR] Jalur RNN hanya menerima video 4D (N, {bentuk[0]}, {bentuk[1]}, {bentuk[2]}), "
            f"tetapi {nama} berbentuk {X.shape}. Fallback sensor 2D dinonaktifkan."
        )


def muat_info_val(sesi_dir: Path | None, n_val: int) -> tuple[np.ndarray | None, np.ndarray | None]:
    """Reproduksi metadata duty & flag sisa_putar pada split validasi tanpa decoding ulang citra."""
    akar_sesi = sesi_dir if sesi_dir is not None else data.DATA_DIR
    kamera_dir = akar_sesi / "kamera"
    akt_path = akar_sesi / "aktuator.csv"
    if not kamera_dir.is_dir() or not akt_path.is_file():
        return None, None

    df_akt = pd.read_csv(akt_path)
    df_kipas = df_akt[df_akt["nama"] == "kipas"].sort_values("t_host").reset_index(drop=True)
    daftar_frame = sorted(list(kamera_dir.glob("*.jpg")) + list(kamera_dir.glob("*.png")))
    if not daftar_frame:
        return None, None

    t_awal = float(df_kipas["t_host"].iloc[0])
    frame_times = np.array(
        [data._ekstrak_t_frame(p, i, t_awal) for i, p in enumerate(daftar_frame)],
        dtype=np.float64,
    )

    grup_list: list[int] = []
    grup_duty: dict[int, int] = {}
    grup_prev: dict[int, int] = {}
    prev_nz = 0

    for uid, row in df_kipas.iterrows():
        t_mulai = float(row["t_host"])
        t_selesai = (
            float(df_kipas["t_host"].iloc[uid + 1])
            if uid + 1 < len(df_kipas)
            else max(t_mulai + data.DURASI_KONDISI_DETIK, float(frame_times[-1]) + 1e-3)
        )
        idx_kondisi = np.where((frame_times >= t_mulai) & (frame_times < t_selesai))[0]
        idx_stabil = idx_kondisi[data.BUANG_AWAL_FRAME :]
        n_jendela = len(idx_stabil) // data.PANJANG_URUTAN
        val_pwm = int(round(float(row["nilai"])))
        if n_jendela > 0:
            grup_duty[int(uid)] = val_pwm
            grup_prev[int(uid)] = prev_nz
            grup_list.extend([int(uid)] * n_jendela)
        if val_pwm > 0:
            prev_nz = val_pwm
        elif n_jendela > 0:
            prev_nz = 0

    grup = np.asarray(grup_list, dtype=np.int64)
    if len(np.unique(grup)) < 3:
        grup = np.arange(len(grup), dtype=np.int64) // 4
    _, idx_val, _ = data._pisah_per_ulangan(grup)
    if len(idx_val) != n_val:
        return None, None

    duty_val = np.array([grup_duty[int(g)] for g in grup[idx_val]], dtype=np.int64)
    sisa_val = np.array(
        [grup_duty[int(g)] == 0 and grup_prev[int(g)] >= 64 for g in grup[idx_val]],
        dtype=bool,
    )
    return duty_val, sisa_val


def hitung_metrik_s0_s1(
    y_val: np.ndarray,
    pred_val: np.ndarray,
    sisa_val: np.ndarray | None = None,
    duty_val: np.ndarray | None = None,
) -> dict:
    """Hitung MAE/RMSE/R2 keseluruhan (S0), tanpa putaran sisa (S1), dan per taraf duty."""
    y = np.asarray(y_val, dtype=np.float64).ravel()
    p = np.asarray(pred_val, dtype=np.float64).ravel()
    reg = metrik_regresi(y, p)
    hasil: dict = {
        "val_mae_s0": round(reg["mae"], 4),
        "val_rmse_s0": round(reg["rmse"], 4),
        "val_r2_s0": round(reg["r2"], 4),
        "n_val": int(len(y)),
    }
    if sisa_val is not None and len(sisa_val) == len(y) and (~sisa_val).any():
        e = np.abs(y - p)
        hasil["val_mae_s1_tanpa_sisa"] = round(float(e[~sisa_val].mean()), 4)
        hasil["n_val_tanpa_sisa"] = int((~sisa_val).sum())
        hasil["val_mae_sisa_putar"] = round(float(e[sisa_val].mean()), 4) if sisa_val.any() else None
        hasil["n_sisa_putar"] = int(sisa_val.sum())
    if duty_val is not None and len(duty_val) == len(y):
        e = np.abs(y - p)
        hasil["mae_per_duty"] = {
            str(d): round(float(e[duty_val == d].mean()), 4)
            for d in DUTY_LEVELS
            if (duty_val == d).any()
        }
    return hasil


def hitung_metrik_klasifikasi(
    y_val: np.ndarray,
    logits_val: np.ndarray,
    sisa_val: np.ndarray | None = None,
    duty_val: np.ndarray | None = None,
) -> dict:
    """Evaluasi varian T1 klasifikasi 9 taraf termasuk akurasi, macro-F1, dan kebingungan 224 vs 255."""
    y_cls = y_ke_kelas(y_val)
    pred_cls = logits_val.argmax(axis=1)
    pred_duty = kelas_ke_persen(pred_cls)

    idx_224 = DUTY_LEVELS.index(224)
    idx_255 = DUTY_LEVELS.index(255)
    m_224 = y_cls == idx_224
    m_255 = y_cls == idx_255

    hasil = hitung_metrik_s0_s1(y_val, pred_duty, sisa_val=sisa_val, duty_val=duty_val)
    hasil.update(
        {
            "val_acc": round(akurasi(y_cls, pred_cls), 4),
            "val_macro_f1": round(macro_f1(y_cls, pred_cls), 4),
            "kebingungan_224_vs_255": {
                "n_224": int(m_224.sum()),
                "224_tebak_224": int(((y_cls == idx_224) & (pred_cls == idx_224)).sum()),
                "224_tebak_255": int(((y_cls == idx_224) & (pred_cls == idx_255)).sum()),
                "n_255": int(m_255.sum()),
                "255_tebak_255": int(((y_cls == idx_255) & (pred_cls == idx_255)).sum()),
                "255_tebak_224": int(((y_cls == idx_255) & (pred_cls == idx_224)).sum()),
            },
        }
    )
    return hasil


def ukur_latensi_ms(model: nn.Module, contoh: np.ndarray, ulang: int = 20) -> float:
    model.eval()
    x = torch.tensor(contoh[:1], dtype=torch.float32)
    waktu: list[float] = []
    with torch.no_grad():
        for _ in range(ulang + 3):
            t0 = time.perf_counter()
            model(x)
            waktu.append(time.perf_counter() - t0)
    return round(float(np.median(waktu[3:])) * 1000.0, 2)


def _prediksi_batch(model: nn.Module, X: np.ndarray, batch_size: int = 64) -> np.ndarray:
    model.eval()
    keluaran: list[np.ndarray] = []
    with torch.no_grad():
        for i in range(0, len(X), batch_size):
            xb = torch.tensor(X[i : i + batch_size], dtype=torch.float32)
            keluaran.append(model(xb).cpu().numpy())
    return np.concatenate(keluaran, axis=0)


def latih_konfigurasi(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    *,
    seed: int = 1,
    input_mode: str = "diff",
    rnn_type: str = "gru",
    hidden_dim: int = 64,
    task_mode: str = "regresi",
    epochs: int = 20,
    batch_size: int = 32,
    lr: float = 1e-3,
    weight_decay: float = 1e-4,
    dropout: float = 0.2,
    pakai_scheduler: bool = True,
    simpan_best: bool = True,
) -> tuple[VideoKipasRNN, np.ndarray, dict]:
    """Latih VideoKipasRNN dan kembalikan (model terbaik, output_val, ringkasan_latih)."""
    atur_seed(seed)
    t_latih = time.time()

    num_classes = len(DUTY_LEVELS) if task_mode == "klasifikasi" else 1
    model = VideoKipasRNN(
        input_mode=input_mode,
        rnn_type=rnn_type,
        hidden_dim=hidden_dim,
        dropout=dropout,
        num_classes=num_classes,
    )

    y_tr_tensor = (
        torch.tensor(y_ke_kelas(y_train), dtype=torch.long)
        if task_mode == "klasifikasi"
        else torch.tensor(y_train, dtype=torch.float32)
    )
    gen = torch.Generator().manual_seed(seed)
    loader = DataLoader(
        TensorDataset(torch.tensor(X_train, dtype=torch.float32), y_tr_tensor),
        batch_size=batch_size,
        shuffle=True,
        generator=gen,
    )

    criterion: nn.Module = nn.CrossEntropyLoss() if task_mode == "klasifikasi" else nn.L1Loss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    scheduler = (
        torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=max(1, epochs))
        if pakai_scheduler
        else None
    )

    best_score = float("inf")
    best_epoch = epochs
    best_state = copy.deepcopy(model.state_dict())
    riwayat: list[dict] = []

    for ep in range(1, epochs + 1):
        model.train()
        total_loss = 0.0
        for bx, by in loader:
            optimizer.zero_grad()
            out = model(bx)
            loss = criterion(out, by)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            total_loss += float(loss.item()) * len(by)
        if scheduler is not None:
            scheduler.step()

        train_loss = total_loss / len(y_train)
        raw_val = _prediksi_batch(model, X_val)
        if task_mode == "klasifikasi":
            pred_duty = kelas_ke_persen(raw_val.argmax(axis=1))
            val_mae = float(np.abs(y_val - pred_duty).mean())
            val_acc = akurasi(y_ke_kelas(y_val), raw_val.argmax(axis=1))
            skor = -val_acc
            riwayat.append(
                {"epoch": ep, "train_loss": round(train_loss, 4), "val_mae": round(val_mae, 4), "val_acc": round(val_acc, 4)}
            )
        else:
            pred_clip = np.clip(raw_val, 0.0, 100.0)
            val_mae = float(np.abs(y_val - pred_clip).mean())
            skor = val_mae
            riwayat.append({"epoch": ep, "train_loss": round(train_loss, 4), "val_mae": round(val_mae, 4)})

        if simpan_best and skor < best_score:
            best_score = skor
            best_epoch = ep
            best_state = copy.deepcopy(model.state_dict())

    if simpan_best:
        model.load_state_dict(best_state)

    out_val = _prediksi_batch(model, X_val)
    if task_mode == "regresi":
        out_val = np.clip(out_val, 0.0, 100.0).astype(np.float32)

    info = {
        "n_parameter": int(sum(p.numel() for p in model.parameters())),
        "epoch_terbaik": int(best_epoch),
        "durasi_latih_s": round(time.time() - t_latih, 2),
        "latensi_ms": ukur_latensi_ms(model, X_val),
        "riwayat": riwayat,
    }
    return model, out_val, info


def _fitur_non_dl(X: np.ndarray) -> dict[str, np.ndarray]:
    """Ekstrak fitur beda-frame dan tekstur pada urutan video (N, 10, 64, 64)."""
    X64 = np.asarray(X, dtype=np.float64)
    diff = np.abs(np.diff(X64, axis=1)).mean(axis=(1, 2, 3))
    return {
        "energi": diff,
        "log_energi": np.log(diff + 1e-4),
        "temporal": X64.std(axis=1).mean(axis=(1, 2)),
        "tekstur": X64.std(axis=(2, 3)).mean(axis=1),
    }


def evaluasi_non_dl(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    sisa_val: np.ndarray | None = None,
    duty_val: np.ndarray | None = None,
) -> dict[str, dict]:
    """Evaluasi pembanding non-DL tim (energi saja N0 dan +fitur tekstur N1) pada split identik."""
    ftr, fva = _fitur_non_dl(X_train), _fitur_non_dl(X_val)
    calon = {
        "N0_energi_saja": ["energi"],
        "N1_fitur4_tekstur": ["energi", "log_energi", "temporal", "tekstur"],
    }
    hasil: dict[str, dict] = {}
    for nama, kolom in calon.items():
        des_tr = np.column_stack([np.ones(len(X_train))] + [ftr[k] for k in kolom])
        des_va = np.column_stack([np.ones(len(X_val))] + [fva[k] for k in kolom])
        w, *_ = np.linalg.lstsq(des_tr, y_train.astype(np.float64), rcond=None)
        pred = np.clip(des_va @ w, 0.0, 100.0)
        hasil[nama] = hitung_metrik_s0_s1(y_val, pred, sisa_val=sisa_val, duty_val=duty_val)
    # Penebak konstanta rata-rata latih
    pred_mean = np.full(len(y_val), float(y_train.mean()), dtype=np.float64)
    hasil["baseline_rata_latih"] = hitung_metrik_s0_s1(y_val, pred_mean, sisa_val=sisa_val, duty_val=duty_val)
    return hasil
