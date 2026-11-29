
# Catatan Model 123450103 — Transfer Learning

## 1. Tujuan Eksperimen

Membandingkan tiga arsitektur pretrained CNN
untuk estimasi duty PWM kipas berdasarkan
urutan 10 frame video.

## 2. Kandidat Arsitektur

| Model | Pretrained Weights | Temporal Aggregation | Feature Dim |
|---|---|---|---|
| ResNet18 | ImageNet1K_V1 | Temporal Conv1D (128) | 512 |
| MobileNetV3-Large | ImageNet1K_V1 | Temporal Conv1D (128) | 960 |
| EfficientNet-B0 | ImageNet1K_V1 | Temporal Conv1D (128) | 1280 |

Seluruh model menggunakan pipeline 4 tahap:
1. Konversi 10 frame grayscale → 3-channel, upsample ke 128×128.
2. Ekstraksi fitur spasial per frame → sekuens `(B, 10, D)`.
3. Temporal Conv1D (2 lapis conv1d kernel=3, BN, ReLU, lalu mean pool) → `(B, 128)`.
4. Regression head MLP → prediksi skalar % duty `(B,)`.

**Catatan:** Versi awal menggunakan temporal average pooling (`mean(dim=1)`), yang terbukti
membuat model *permutation-invariant* terhadap urutan frame sehingga prediksi kolaps ke
nilai rata-rata (R² < 0). Setelah diganti Temporal Conv1D (Opsi A), ketiga model mencapai
R² > 0.94 dan MAE < 6%.

## 3. Alasan Pemilihan Arsitektur

- **ResNet18:** baseline residual CNN dengan kompleksitas moderat (11.4M param total, 263K terlatih).
- **MobileNetV3-Large:** kandidat efisiensi komputasi (3.4M param total, 435K terlatih, latensi terendah 189 ms).
- **EfficientNet-B0:** kandidat compound scaling (4.6M param total, 558K terlatih).

Pemilihan akhir didasarkan pada hasil eksperimen,
bukan asumsi performa dari ImageNet.

## 4. Rancangan Eksperimen

- **Input:** urutan 10 frame (10 fps), bentuk `(N, 10, 64, 64)` hasil crop ROI kipas dan standardisasi Z-score dari data latih (`src.protokol.data.muat()`), di-upsample bilinear ke `128×128` dan direplikasi ke 3 kanal (tanpa fallback sensor 2D).
- **Tugas:** regresi (`TUGAS = "regresi"`).
- **Output:** satu nilai duty PWM (`% duty`, skala `0–100`).
- **Temporal modeling:** `TemporalConv1D(D → 128)` — dua lapis Conv1d(kernel=3, padding=1) + BN + ReLU, lalu mean pool atas dimensi waktu.
- **Optimizer:** Adam, `lr=1e-3`, `weight_decay=0.0`.
- **Loss:** `L1Loss` (MAE), konsisten dengan metrik komparasi utama tim.
- **Regularisasi:** Dropout 0.2 (pada MLP regression head).
- **Preprocessing & BatchNorm:** mengikuti input terstandarisasi Z-score protokol; mode `frozen` menjaga backbone tetap di `.eval()` agar statistik ImageNet tidak rusak, sedangkan mode `partial` menyetel `BatchNorm2d.momentum = 0.1` pada blok yang dibuka.
- **Feature caching:** Pada mode `frozen`, fitur backbone diekstrak sekali untuk seluruh dataset, lalu hanya temporal + head yang dilatih (mempercepat iterasi ~10×).
- **Data split:** berdasarkan grup/ulangan (`SEED_SPLIT = 2026`), tanpa group leakage.
- **Evaluator:** `src.common.evaluate` (untuk data resmi `data/`); untuk uji `--sesi-dir` simulasi memakai `metrik_regresi` pada `y_val` sesi yang sama.

## 5. Hyperparameter Search

Dilakukan pada setiap arsitektur dengan
jumlah percobaan dan anggaran optimasi sebanding.
(Akan diisi setelah ablation study.)

## 6. Ablation Study

1. **Ablation 1:** Frozen backbone vs partial fine-tuning (unfreeze blok terakhir).
2. **Ablation 2:** Linear head vs MLP head (128 + Dropout 0.2).

Konfigurasi dasar: MobileNetV3-Large, Conv1D temporal, seed 1, 20 epoch, batch 32, lr 1e-3.

### Hasil Ablation

| Varian | Train Mode | Head | Param Terlatih | MAE (%) | RMSE (%) | R² | Epoch Terbaik | Durasi (s) |
|---|---|---|---|---|---|---|---|---|
| Baseline (Opsi A) | `frozen` | `mlp` | 435,201 | 4.62 | 6.16 | 0.965 | 20 | 645 |
| **Ablation 1** | **`partial`** | `mlp` | 2,185,441 | **3.23** | **4.22** | **0.984** | 20 | 7,801* |
| Ablation 2 | `frozen` | `linear` | 418,689 | 5.75 | 7.79 | 0.944 | 20 | 1,052* |

*\*Ablation 1 dan 2 dijalankan paralel di CPU.*

**Temuan Ablation:**
- **Frozen vs Partial:** Membuka blok terakhir (`partial`, `features[-3:]`) menurunkan MAE dari `4.62%` menjadi `3.23%` (−30.1%) dan meningkatkan R² dari `0.965` menjadi `0.984`, namun durasi pelatihan jauh lebih lama (~130 menit vs ~10.7 menit) karena tidak dapat menggunakan *feature caching* pada CPU.
- **Linear vs MLP Head:** `mlp` head (`4.62%`) mengungguli `linear` head (`5.75%`) dengan selisih `1.13%` MAE.

## 7. Perbandingan Tiga Model (Seed 1, Simulasi, Conv1D)

| Model | MAE (%) | RMSE (%) | R² | Latensi (ms) | Epoch Terbaik | Durasi (s) |
|---|---|---|---|---|---|---|
| **MobileNetV3-Large** 🏆 | **4.62** | **6.16** | **0.965** | **189** | 20 | 645 |
| EfficientNet-B0 | 5.44 | 6.80 | 0.957 | 343 | 18 | 625 |
| ResNet18 | 5.74 | 7.70 | 0.945 | 407 | 7 | 509 |

### Perbandingan dengan baseline dan avg-pool (lama)

| Model | MAE (%) | R² | Catatan |
|---|---|---|---|
| Baseline mean(y_train) | 31.28 | −0.108 | Prediktor konstan |
| Baseline median(y_train) | 30.40 | −0.062 | Prediktor konstan |
| MobileNetV3 avg-pool (lama) | 28.18 | −0.140 | Prediksi kolaps, std=1.11% |
| EfficientNet-B0 avg-pool (lama) | 28.10 | −0.023 | Prediksi kolaps, std=0.75% |
| ResNet18 avg-pool (lama) | 30.29 | −0.058 | Prediksi kolaps, std=6.55% |
| **MobileNetV3 Conv1D (Opsi A)** | **4.62** | **0.965** | **std=32.99%, rasio=1.00** |
| **EfficientNet-B0 Conv1D** | **5.44** | **0.957** | — |
| **ResNet18 Conv1D** | **5.74** | **0.945** | — |

## 8. Evaluasi Implementasi

| Model | Param Total | Param Terlatih | ONNX Size (KB) | Latency (ms) |
|---|---|---|---|---|
| ResNet18 | 11,439,681 | 263,169 | (belum diukur) | 407 |
| MobileNetV3-Large | 3,407,153 | 435,201 | 431.37 | 189 |
| EfficientNet-B0 | 4,565,629 | 558,081 | (belum diukur) | 343 |

## 9. Pemilihan Model Terbaik

Model terpilih ditentukan berdasarkan
validation MAE, kestabilan tiga seed,
ukuran model, dan latensi pada laptop meja.

## 10. Kesimpulan

[Diisi setelah eksperimen selesai.]
