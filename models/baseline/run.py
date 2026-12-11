"""Pembanding Non-Deep Learning Tim 17 (Sprint 2 DoD A).

Perintah resmi:
    python models/baseline/run.py --seed 1

Fitur:
- N0: Energi beda-bingkai saja + Regresi Ridge
- N1: Energi beda-bingkai + log energi, simpangan temporal, dan tekstur spasial + Regresi Ridge
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from src.common import manifest, split
from src.protokol import data


def ekstrak_fitur_n0(X: np.ndarray) -> np.ndarray:
    """N0: Energi beda-bingkai (frame-difference energy) saja."""
    X = np.asarray(X, dtype=np.float32)
    if X.ndim != 4:
        return X.reshape(len(X), -1)
    diff = np.diff(X, axis=1)  # (N, 9, 64, 64)
    energi_t = np.mean(diff ** 2, axis=(2, 3))  # (N, 9)
    abs_t = np.mean(np.abs(diff), axis=(2, 3))  # (N, 9)
    return np.hstack([
        np.mean(energi_t, axis=1, keepdims=True),
        np.std(energi_t, axis=1, keepdims=True),
        np.max(energi_t, axis=1, keepdims=True),
        np.mean(abs_t, axis=1, keepdims=True),
        np.std(abs_t, axis=1, keepdims=True),
    ]).astype(np.float32)


def ekstrak_fitur_n1(X: np.ndarray) -> np.ndarray:
    """N1: N0 + log energi, simpangan temporal piksel, dan fitur tekstur spasial."""
    X = np.asarray(X, dtype=np.float32)
    if X.ndim != 4:
        return X.reshape(len(X), -1)
    f_n0 = ekstrak_fitur_n0(X)
    diff = np.diff(X, axis=1)
    energi_t = np.mean(diff ** 2, axis=(2, 3)) + 1e-8
    log_energi = np.log(energi_t)

    # Simpangan temporal per piksel sepanjang 10 frame
    std_temporal = np.std(X, axis=1)  # (N, 64, 64)
    mean_intensitas = np.mean(X, axis=(1, 2, 3), keepdims=False)[:, None]
    std_spasial = np.std(X, axis=(2, 3))  # (N, 10)

    # Tekstur spasial: gradien horizontal & vertikal (tepi bilah kipas)
    gx = np.diff(X, axis=3)
    gy = np.diff(X, axis=2)
    tekstur_gx = np.mean(np.abs(gx), axis=(1, 2, 3))[:, None]
    tekstur_gy = np.mean(np.abs(gy), axis=(1, 2, 3))[:, None]
    tekstur_lap = np.mean(gx[:, :, :-1, :] ** 2 + gy[:, :, :, :-1] ** 2, axis=(1, 2, 3))[:, None]

    # Rasio energi gerak terhadap energi tekstur statis (invarian terhadap lampu 0 vs 255)
    rasio_gerak_tekstur = f_n0[:, [0]] / (tekstur_lap + 1e-6)

    return np.hstack([
        f_n0,
        np.mean(log_energi, axis=1, keepdims=True),
        np.std(log_energi, axis=1, keepdims=True),
        np.mean(std_temporal, axis=(1, 2))[:, None],
        np.std(std_temporal, axis=(1, 2))[:, None],
        np.percentile(std_temporal, 90, axis=(1, 2))[:, None],
        mean_intensitas,
        np.mean(std_spasial, axis=1, keepdims=True),
        tekstur_gx,
        tekstur_gy,
        tekstur_lap,
        rasio_gerak_tekstur,
    ]).astype(np.float32)


def latih_ridge(
    F_tr: np.ndarray,
    y_tr: np.ndarray,
    F_va: np.ndarray,
    seed: int = 1,
    lam: float = 1.0,
    pakai_bobot_kelas: bool = True,
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = len(F_tr)
    # Bootstrap/subsample deterministik 90% per seed untuk mengukur stabilitas lintas seed
    idx = rng.choice(n, size=max(10, int(round(0.9 * n))), replace=True) if seed != 1 else np.arange(n)
    X_sub = F_tr[idx]
    y_sub = y_tr[idx]

    mu = X_sub.mean(axis=0, keepdims=True)
    sd = X_sub.std(axis=0, keepdims=True) + 1e-6
    X_tr_n = (X_sub - mu) / sd
    X_va_n = (F_va - mu) / sd

    if pakai_bobot_kelas:
        # Pembobotan seimbang berdasarkan frekuensi taraf duty bulat
        taraf_bulat = np.round(y_sub).astype(int)
        unik, hitung = np.unique(taraf_bulat, return_counts=True)
        peta_bobot = {u: (len(y_sub) / (len(unik) * c)) for u, c in zip(unik, hitung)}
        w_sampel = np.array([peta_bobot[t] for t in taraf_bulat], dtype=np.float32)
    else:
        w_sampel = np.ones(len(y_sub), dtype=np.float32)

    Xb = np.hstack([X_tr_n, np.ones((len(X_tr_n), 1), dtype=np.float32)])
    W_diag = w_sampel[:, None]
    A = (Xb * W_diag).T @ Xb + lam * np.eye(Xb.shape[1], dtype=np.float32)
    beta = np.linalg.solve(A, (Xb * W_diag).T @ y_sub.astype(np.float32))
    pred = np.hstack([X_va_n, np.ones((len(X_va_n), 1), dtype=np.float32)]) @ beta
    return np.clip(pred, 0.0, 100.0).astype(np.float32)


def hitung_metrik(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    mae = float(np.mean(np.abs(y_true - y_pred)))
    rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))
    ss_res = float(np.sum((y_true - y_pred) ** 2))
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    r2 = float(1.0 - ss_res / ss_tot) if ss_tot > 0 else 0.0
    return {"mae": round(mae, 6), "rmse": round(rmse, 6), "r2": round(r2, 6)}


def mask_tanpa_putaran_sisa(X_val: np.ndarray, y_val: np.ndarray) -> np.ndarray:
    gerak = np.mean(np.abs(np.diff(X_val, axis=1)), axis=(1, 2, 3))
    is_zero = y_val < 0.1
    gerak_zero = gerak[is_zero]
    ambang = float(np.percentile(gerak_zero, 50) * 1.5) if len(gerak_zero) >= 4 else float(np.median(gerak))
    return ~(is_zero & (gerak > ambang))


def hitung_data_hash_lokal() -> str:
    m = manifest.baca()
    h = hashlib.sha256()
    for nama in sorted(m["berkas"]):
        p = Path(nama)
        if not p.exists() and nama == "data/label.csv" and Path("data/latih.csv").exists():
            p = Path("data/latih.csv")
        h.update(nama.encode("utf-8"))
        with p.open("rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    h.update(f"split:{split.SEED_SPLIT}".encode())
    return h.hexdigest()[:32]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--varian", choices=["N0", "N1"], default="N1")
    parser.add_argument("--perangkat", default="cpu laptop")
    args = parser.parse_args()

    t0 = time.time()
    X_train, y_train, X_val, y_val, _, _ = data.muat()
    mask_s1 = mask_tanpa_putaran_sisa(X_val, y_val)

    # Ablation N0 vs N1 (seed 1)
    t_n0 = time.time()
    F_tr_n0, F_va_n0 = ekstrak_fitur_n0(X_train), ekstrak_fitur_n0(X_val)
    pred_n0 = latih_ridge(F_tr_n0, y_train, F_va_n0, seed=1, pakai_bobot_kelas=False)
    dur_n0 = round(time.time() - t_n0, 3)
    met_n0_s0 = hitung_metrik(y_val, pred_n0)
    met_n0_s1 = hitung_metrik(y_val[mask_s1], pred_n0[mask_s1])

    t_n1 = time.time()
    F_tr_n1, F_va_n1 = ekstrak_fitur_n1(X_train), ekstrak_fitur_n1(X_val)
    pred_n1_s1 = latih_ridge(F_tr_n1, y_train, F_va_n1, seed=1, pakai_bobot_kelas=True)
    dur_n1 = round(time.time() - t_n1, 3)
    met_n1_s0 = hitung_metrik(y_val, pred_n1_s1)
    met_n1_s1 = hitung_metrik(y_val[mask_s1], pred_n1_s1[mask_s1])

    # Konfigurasi akhir pemenang (N1) untuk 3 seed: 1, 2, 3
    per_seed = []
    for s in [1, 2, 3]:
        ts = time.time()
        p_s = pred_n1_s1 if s == 1 else latih_ridge(F_tr_n1, y_train, F_va_n1, seed=s, pakai_bobot_kelas=True)
        d_s = round(time.time() - ts, 3) if s != 1 else dur_n1
        m0 = hitung_metrik(y_val, p_s)
        m1 = hitung_metrik(y_val[mask_s1], p_s[mask_s1])
        per_seed.append({"seed": s, "s0": m0, "s1": m1, "durasi_detik": d_s})

    durasi_total = round(time.time() - t0, 1)
    dhash = hitung_data_hash_lokal()

    out_dir = Path("results") / "baseline"
    out_dir.mkdir(parents=True, exist_ok=True)
    pred_terpilih = pred_n0 if args.varian == "N0" else (
        pred_n1_s1 if args.seed == 1 else latih_ridge(F_tr_n1, y_train, F_va_n1, seed=args.seed, pakai_bobot_kelas=True)
    )
    np.save(out_dir / "pred_val.npy", pred_terpilih)

    metrik_aktif = hitung_metrik(y_val, pred_terpilih)
    metrics_json = {
        "metrik": {
            "val_rmse": metrik_aktif["rmse"],
            "val_mae": metrik_aktif["mae"],
            "val_r2": metrik_aktif["r2"],
        },
        "seed": args.seed,
        "data_hash": dhash,
        "perangkat": args.perangkat,
        "model": f"baseline_ridge_{args.varian.lower()}",
        "n_val": int(len(y_val)),
        "n_test": 0,
        "durasi_detik": durasi_total,
    }
    (out_dir / "metrics.json").write_text(json.dumps(metrics_json, indent=2), encoding="utf-8")

    summary = {
        "ablation_n0_vs_n1_seed1": {
            "N0_energi_saja": {"s0": met_n0_s0, "s1": met_n0_s1, "n_fitur": int(F_tr_n0.shape[1]), "durasi_detik": dur_n0},
            "N1_energi_log_temporal_tekstur": {"s0": met_n1_s0, "s1": met_n1_s1, "n_fitur": int(F_tr_n1.shape[1]), "durasi_detik": dur_n1},
        },
        "konfigurasi_akhir_n1_3_seed": {
            "per_seed": per_seed,
            "s0_mae_mean": round(float(np.mean([x["s0"]["mae"] for x in per_seed])), 6),
            "s0_mae_std": round(float(np.std([x["s0"]["mae"] for x in per_seed], ddof=1)), 6),
            "s0_rmse_mean": round(float(np.mean([x["s0"]["rmse"] for x in per_seed])), 6),
            "s0_rmse_std": round(float(np.std([x["s0"]["rmse"] for x in per_seed], ddof=1)), 6),
            "s0_r2_mean": round(float(np.mean([x["s0"]["r2"] for x in per_seed])), 6),
            "s0_r2_std": round(float(np.std([x["s0"]["r2"] for x in per_seed], ddof=1)), 6),
            "s1_mae_mean": round(float(np.mean([x["s1"]["mae"] for x in per_seed])), 6),
            "s1_mae_std": round(float(np.std([x["s1"]["mae"] for x in per_seed], ddof=1)), 6),
        },
    }
    (out_dir / "sprint2_nondl_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
