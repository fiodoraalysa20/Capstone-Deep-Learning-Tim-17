"""Script audit Opsi A (Temporal Conv1D) — dijalankan setelah run.py selesai.

Memeriksa:
1. Distribusi y_val vs pred_val
2. Metrik MAE / RMSE / R² vs baseline
3. Permutation invariance (arsitektur baru)
4. Grafik diagnostik
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR))

from src.protokol import data  # noqa
from src.common.evaluate import metrik_regresi  # noqa

ART_DIR = Path(r"C:\Users\ginda fajar\.gemini\antigravity\brain\a9f734f6-372a-46f3-8847-937923b3ba0e")

# ------------------------------------------------------------------ #
# Muat data simulasi
# ------------------------------------------------------------------ #
SESI_DIR = AKAR / "proyek_kipas_simulasi/data/simulasi/t17_20261104_111608"
X_train, y_train, X_val, y_val, X_test, y_test = data.muat(SESI_DIR)
print(f"Data: train={X_train.shape}, val={X_val.shape}")

y_val_f = y_val.astype(np.float64)
y_train_f = y_train.astype(np.float64)

# ------------------------------------------------------------------ #
# Baca pred_val dari run terakhir (MobileNetV3 conv1d)
# ------------------------------------------------------------------ #
OUT_DIR = AKAR / "results/123450103"
pred_val_path = OUT_DIR / "simulasi_pred_val.npy"
if not pred_val_path.exists():
    print("[AUDIT] simulasi_pred_val.npy tidak ditemukan! Jalankan run.py terlebih dahulu.")
    sys.exit(1)

pred_val = np.load(pred_val_path).astype(np.float64)

print(f"\n=== Distribusi y_val ===")
print(f"  min={y_val_f.min():.2f}, max={y_val_f.max():.2f}, mean={y_val_f.mean():.2f}, std={y_val_f.std():.2f}")
print(f"\n=== Distribusi pred_val (MobileNetV3 conv1d) ===")
print(f"  min={pred_val.min():.2f}, max={pred_val.max():.2f}, mean={pred_val.mean():.2f}, std={pred_val.std():.2f}")
rasio_std = pred_val.std() / y_val_f.std()
print(f"  Rasio std pred/y_val: {rasio_std:.4f}  (avg-pool lama: 0.034)")
print(f"  Pred di luar [0,100]: {((pred_val < 0) | (pred_val > 100)).sum()} sampel")

# ------------------------------------------------------------------ #
# Metrik
# ------------------------------------------------------------------ #
def hitung_metrik(y_true, y_pred, label):
    mae  = float(np.abs(y_true - y_pred).mean())
    rmse = float(np.sqrt(((y_true - y_pred)**2).mean()))
    ss_res = ((y_true - y_pred)**2).sum()
    ss_tot = ((y_true - y_true.mean())**2).sum()
    r2 = float(1 - ss_res/ss_tot) if ss_tot > 0 else float("nan")
    print(f"\n=== {label} ===")
    print(f"  MAE={mae:.4f} | RMSE={rmse:.4f} | R²={r2:.4f}")
    return {"label": label, "mae": round(mae,6), "rmse": round(rmse,6), "r2": round(r2,6)}

results = []
results.append(hitung_metrik(y_val_f, np.full_like(y_val_f, y_train_f.mean()),    "Baseline mean(y_train)"))
results.append(hitung_metrik(y_val_f, np.full_like(y_val_f, np.median(y_train_f)),"Baseline median(y_train)"))
results.append(hitung_metrik(y_val_f, pred_val, "MobileNetV3-Large conv1d (Opsi A, seed=1)"))

# ------------------------------------------------------------------ #
# Audit permutation invariance — menggunakan model BARU (untrained)
# Cukup untuk membuktikan arsitektur conv1d TIDAK invariant terhadap permutasi
# ------------------------------------------------------------------ #
print("\n=== Audit Permutation Invariance (arsitektur untrained) ===")

import importlib.util as _ilu
_spec = _ilu.spec_from_file_location("_tl_model_audit", AKAR / "models/123450103/model.py")
_mod  = _ilu.module_from_spec(_spec)
sys.modules["_tl_model_audit"] = _mod   # harus diregister agar dataclass.__module__ valid
_spec.loader.exec_module(_mod)

model_audit = _mod.VideoKipasTL(
    backbone_name="mobilenet_v3_large",
    train_mode="frozen",
    temporal_type="conv1d",
    temporal_dim=128,
    head_type="mlp",
    img_size=128,
)
model_audit.eval()

rng = np.random.default_rng(99)
idx_sample = rng.integers(0, len(X_val), size=4)
sample_np = X_val[idx_sample].astype(np.float32)
sample    = torch.from_numpy(np.ascontiguousarray(sample_np))

torch.manual_seed(0)
with torch.no_grad():
    pred_asli  = model_audit(sample).numpy()
    pred_balik = model_audit(sample.flip(1)).numpy()
    idx_acak   = torch.randperm(10, generator=torch.Generator().manual_seed(42))
    pred_acak  = model_audit(sample[:, idx_acak]).numpy()

max_diff_balik = float(np.abs(pred_asli - pred_balik).max())
max_diff_acak  = float(np.abs(pred_asli - pred_acak).max())
print(f"  pred_asli  : {pred_asli.round(4)}")
print(f"  pred_balik : {pred_balik.round(4)}")
print(f"  pred_acak  : {pred_acak.round(4)}")
print(f"  max|pred_asli - pred_balik| = {max_diff_balik:.6f}  (avg-pool lama: 3.81e-6)")
print(f"  max|pred_asli - pred_acak|  = {max_diff_acak:.6f}")
peka = max_diff_balik > 0.01
print(f"  Peka urutan temporal? {'YA ✓' if peka else 'TIDAK ✗ (masih mirip rata-rata)'}")

# ------------------------------------------------------------------ #
# Simpan laporan JSON
# ------------------------------------------------------------------ #
laporan = {
    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
    "backbone": "mobilenet_v3_large",
    "temporal_type": "conv1d",
    "temporal_dim": 128,
    "seed": 1,
    "distribusi_y_val": {
        "min": float(y_val_f.min()), "max": float(y_val_f.max()),
        "mean": float(y_val_f.mean()), "std": float(y_val_f.std()),
    },
    "distribusi_pred_val": {
        "min": float(pred_val.min()), "max": float(pred_val.max()),
        "mean": float(pred_val.mean()), "std": float(pred_val.std()),
        "rasio_std": float(rasio_std),
    },
    "metrik": results,
    "permutation": {
        "max_diff_balik": max_diff_balik,
        "max_diff_acak":  max_diff_acak,
        "peka_urutan": peka,
    },
}
out_json = ART_DIR / "scratch/laporan_audit_opsiA.json"
out_json.parent.mkdir(parents=True, exist_ok=True)
out_json.write_text(json.dumps(laporan, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"\n[AUDIT] Laporan JSON disimpan -> {out_json}")

# ------------------------------------------------------------------ #
# Grafik diagnostik
# ------------------------------------------------------------------ #
fig, axes = plt.subplots(1, 3, figsize=(15, 5))
fig.suptitle("Opsi A: MobileNetV3-Large + Temporal Conv1D (seed=1, 20 epoch)", fontsize=12)

# Scatter aktual vs prediksi
ax = axes[0]
ax.scatter(y_val_f, pred_val, alpha=0.4, s=15, color="steelblue")
mn, mx = min(y_val_f.min(), pred_val.min()), max(y_val_f.max(), pred_val.max())
ax.plot([mn, mx], [mn, mx], "r--", lw=1.2, label="ideal")
ax.set_xlabel("Aktual (% duty)")
ax.set_ylabel("Prediksi (% duty)")
ax.set_title("Aktual vs Prediksi")
m = results[-1]
ax.text(0.05, 0.92, f"MAE={m['mae']:.2f}%  R²={m['r2']:.3f}", transform=ax.transAxes, fontsize=9, color="navy")
ax.legend(fontsize=8)

# Residual plot
ax = axes[1]
residual = y_val_f - pred_val
ax.scatter(pred_val, residual, alpha=0.4, s=15, color="darkorange")
ax.axhline(0, color="r", lw=1.2, linestyle="--")
ax.set_xlabel("Prediksi (% duty)")
ax.set_ylabel("Residual (Aktual − Pred)")
ax.set_title("Grafik Residual")

# Distribusi prediksi vs aktual
ax = axes[2]
ax.hist(y_val_f, bins=25, alpha=0.6, label="Aktual", color="coral", density=True)
ax.hist(pred_val, bins=25, alpha=0.6, label="Prediksi", color="steelblue", density=True)
ax.set_xlabel("% duty PWM")
ax.set_ylabel("Densitas")
ax.set_title("Distribusi: Prediksi vs Aktual")
std_txt = f"std pred={pred_val.std():.1f}  std aktual={y_val_f.std():.1f}"
ax.text(0.05, 0.92, std_txt, transform=ax.transAxes, fontsize=8)
ax.legend()

plt.tight_layout()
chart_path = ART_DIR / "chart_opsiA_mobilenet.png"
plt.savefig(chart_path, dpi=120, bbox_inches="tight")
plt.close()
print(f"[AUDIT] Grafik disimpan -> {chart_path}")
