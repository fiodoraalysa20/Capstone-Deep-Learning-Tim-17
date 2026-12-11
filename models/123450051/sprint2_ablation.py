"""Eksperimen Sprint 2 Jalur CNN (123450051):
- Ablation 1 (seed 1): T0 (Regresi % duty) vs T1 (Klasifikasi 9 taraf PWM + kebingungan 224 vs 255)
- Ablation 2 (seed 1): S0 (Semua klip val) vs S1 (Tanpa klip duty 0 berputar sisa)
- Konfigurasi Akhir (seed 1, 2, 3): Rerata +- simpangan baku + pemantauan duty 255
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import numpy as np

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from src.protokol import data



def hitung_metrik(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    mae = float(np.mean(np.abs(y_true - y_pred)))
    rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))
    ss_res = float(np.sum((y_true - y_pred) ** 2))
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    r2 = float(1.0 - ss_res / ss_tot) if ss_tot > 0 else 0.0
    return {"mae": round(mae, 6), "rmse": round(rmse, 6), "r2": round(r2, 6)}


def mask_tanpa_putaran_sisa(X_val: np.ndarray, y_val: np.ndarray) -> tuple[np.ndarray, int, float]:
    """Deteksi klip duty == 0 yang bilahnya masih berputar sisa berdasarkan beda intensitas antar-frame."""
    if X_val.ndim == 4:
        gerak = np.mean(np.abs(np.diff(X_val, axis=1)), axis=(1, 2, 3))
    else:
        gerak = np.zeros(len(y_val), dtype=np.float32)

    is_zero = y_val < 0.1
    gerak_zero = gerak[is_zero]
    if len(gerak_zero) >= 4:
        # Klip duty 0 yang sudah diam memiliki energi gerak rendah (kuantil 50% bawah);
        # klip di atas 1.5x median gerak diam ditandai sebagai putaran sisa inersia.
        ambang = float(np.percentile(gerak_zero, 50) * 1.5)
    else:
        ambang = float(np.median(gerak)) if len(gerak) > 0 else 0.0

    putaran_sisa = is_zero & (gerak > ambang)
    n_sisa = int(np.sum(putaran_sisa))
    return ~putaran_sisa, n_sisa, round(ambang, 6)


def main() -> None:
    import importlib.util
    spec = importlib.util.spec_from_file_location("run51", os.path.join("models", "123450051", "run.py"))
    run51 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(run51)

    print("Memuat dataset kamera (1x di memori)...", flush=True)
    X_train, y_train, X_val, y_val, _, _ = data.muat()
    mask_s1, n_sisa, ambang_gerak = mask_tanpa_putaran_sisa(X_val, y_val)
    print(f"Total val (S0): {len(y_val)} | Klip duty 0 berputar sisa terdeteksi: {n_sisa} | Sisa bersih (S1): {int(np.sum(mask_s1))}", flush=True)

    # --- ABLATION 1: T0 (Regresi) vs T1 (Klasifikasi 9 taraf) pada seed 1 ---
    t0_start = time.time()
    pred_t0_s1, _, _ = run51.latih_dan_prediksi(X_train, y_train, X_val, seed=1, epochs=10, batch_size=16, mode="regresi")
    dur_t0 = round(time.time() - t0_start, 1)
    met_t0 = hitung_metrik(y_val, pred_t0_s1)

    t1_start = time.time()
    pred_t1_s1, _, pred_kelas_t1 = run51.latih_dan_prediksi(X_train, y_train, X_val, seed=1, epochs=10, batch_size=16, mode="klasifikasi")
    dur_t1 = round(time.time() - t1_start, 1)
    met_t1 = hitung_metrik(y_val, pred_t1_s1)

    true_kelas = run51.duty_ke_kelas(y_val)
    akurasi_t1 = float(np.mean(pred_kelas_t1 == true_kelas))
    f1_per_kelas = []
    for k in range(len(run51.TARAF_PWM)):
        tp = int(np.sum((pred_kelas_t1 == k) & (true_kelas == k)))
        fp = int(np.sum((pred_kelas_t1 == k) & (true_kelas != k)))
        fn = int(np.sum((pred_kelas_t1 != k) & (true_kelas == k)))
        denom = 2 * tp + fp + fn
        f1_per_kelas.append((2 * tp / denom) if denom > 0 else 0.0)
    f1_macro_t1 = float(np.mean(f1_per_kelas))

    # Kebingungan 224 (indeks 7) vs 255 (indeks 8)
    idx_224, idx_255 = 7, 8
    c_224_ke_224 = int(np.sum((true_kelas == idx_224) & (pred_kelas_t1 == idx_224)))
    c_224_ke_255 = int(np.sum((true_kelas == idx_224) & (pred_kelas_t1 == idx_255)))
    c_255_ke_224 = int(np.sum((true_kelas == idx_255) & (pred_kelas_t1 == idx_224)))
    c_255_ke_255 = int(np.sum((true_kelas == idx_255) & (pred_kelas_t1 == idx_255)))

    # --- ABLATION 2: S0 (Semua klip val) vs S1 (Tanpa putaran sisa) pada seed 1 (T0) ---
    met_s0 = met_t0
    met_s1 = hitung_metrik(y_val[mask_s1], pred_t0_s1[mask_s1])

    # --- KONFIGURASI AKHIR (T0 pemenang) pada 3 SEED: 1, 2, 3 ---
    hasil_seeds = []
    pred_seed1_resmi = pred_t0_s1
    dur_seed1_resmi = dur_t0

    for s in [1, 2, 3]:
        ts = time.time()
        if s == 1:
            p_val = pred_t0_s1
            dur = dur_t0
        else:
            p_val, _, _ = run51.latih_dan_prediksi(X_train, y_train, X_val, seed=s, epochs=10, batch_size=16, mode="regresi")
            dur = round(time.time() - ts, 1)

        m_s0 = hitung_metrik(y_val, p_val)
        m_s1 = hitung_metrik(y_val[mask_s1], p_val[mask_s1])
        mask_255 = y_val > 99.0
        mae_255 = float(np.mean(np.abs(y_val[mask_255] - p_val[mask_255]))) if np.any(mask_255) else 0.0
        pred_255_mean = float(np.mean(p_val[mask_255])) if np.any(mask_255) else 0.0

        hasil_seeds.append({
            "seed": s,
            "s0": m_s0,
            "s1": m_s1,
            "mae_duty_255": round(mae_255, 6),
            "pred_duty_255_mean": round(pred_255_mean, 4),
            "durasi_detik": dur,
        })
        print(f"[Seed {s}] S0 MAE={m_s0['mae']:.4f}, RMSE={m_s0['rmse']:.4f} | S1 MAE={m_s1['mae']:.4f} | MAE_255={mae_255:.4f} ({dur}s)", flush=True)

    ringkasan = {
        "ablation_1_regresi_vs_klasifikasi": {
            "T0_regresi": {**met_t0, "durasi_detik": dur_t0},
            "T1_klasifikasi": {
                **met_t1,
                "akurasi": round(akurasi_t1, 6),
                "f1_macro": round(f1_macro_t1, 6),
                "kebingungan_224_vs_255": {
                    "true_224_pred_224": c_224_ke_224,
                    "true_224_pred_255": c_224_ke_255,
                    "true_255_pred_224": c_255_ke_224,
                    "true_255_pred_255": c_255_ke_255,
                    "total_true_224": int(np.sum(true_kelas == idx_224)),
                    "total_true_255": int(np.sum(true_kelas == idx_255)),
                },
                "durasi_detik": dur_t1,
            },
        },
        "ablation_2_putaran_sisa": {
            "n_val_s0": int(len(y_val)),
            "n_klip_putaran_sisa": n_sisa,
            "n_val_s1": int(np.sum(mask_s1)),
            "ambang_gerak_diam": ambang_gerak,
            "S0_semua_klip": met_s0,
            "S1_tanpa_putaran_sisa": met_s1,
        },
        "konfigurasi_akhir_3_seed": {
            "per_seed": hasil_seeds,
            "s0_mae_mean": round(float(np.mean([h["s0"]["mae"] for h in hasil_seeds])), 6),
            "s0_mae_std": round(float(np.std([h["s0"]["mae"] for h in hasil_seeds], ddof=1)), 6),
            "s0_rmse_mean": round(float(np.mean([h["s0"]["rmse"] for h in hasil_seeds])), 6),
            "s0_rmse_std": round(float(np.std([h["s0"]["rmse"] for h in hasil_seeds], ddof=1)), 6),
            "s0_r2_mean": round(float(np.mean([h["s0"]["r2"] for h in hasil_seeds])), 6),
            "s0_r2_std": round(float(np.std([h["s0"]["r2"] for h in hasil_seeds], ddof=1)), 6),
            "s1_mae_mean": round(float(np.mean([h["s1"]["mae"] for h in hasil_seeds])), 6),
            "s1_mae_std": round(float(np.std([h["s1"]["mae"] for h in hasil_seeds], ddof=1)), 6),
            "mae_duty_255_mean": round(float(np.mean([h["mae_duty_255"] for h in hasil_seeds])), 6),
            "mae_duty_255_std": round(float(np.std([h["mae_duty_255"] for h in hasil_seeds], ddof=1)), 6),
            "pred_duty_255_mean": round(float(np.mean([h["pred_duty_255_mean"] for h in hasil_seeds])), 4),
        },
    }

    folder_output = os.path.join("results", "123450051")
    os.makedirs(folder_output, exist_ok=True)
    with open(os.path.join(folder_output, "sprint2_summary.json"), "w", encoding="utf-8") as f:
        json.dump(ringkasan, f, indent=2)

    # Simpan pred_val.npy dan perbarui results/123450051/metrics.json resmi (seed 1) lewat src.common.evaluate
    file_pred = os.path.join(folder_output, "pred_val.npy")
    np.save(file_pred, pred_seed1_resmi)
    subprocess.run([
        sys.executable, "-m", "src.common.evaluate",
        "--nim", "123450051",
        "--model", "cnn",
        "--seed", "1",
        "--pred-val", file_pred,
        "--durasi", f"{dur_seed1_resmi:.1f}",
        "--perangkat", "cpu laptop",
    ], check=True)

    print("\n=== RINGKASAN SPRINT 2 ===")
    print(json.dumps(ringkasan, indent=2))


if __name__ == "__main__":
    main()
