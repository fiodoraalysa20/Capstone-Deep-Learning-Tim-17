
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

Dilakukan pada `mobilenet_v3_large` (`frozen`, `mlp`, `conv1d`, `seed=1`, `20` epoch, `batch_size=32`):

| Varian | `lr` | `temporal_dim` | `dropout` | MAE (%) | RMSE (%) | R² |
|---|---|---|---|---|---|---|
| **Default** | **`1e-3`** | **128** | **0.2** | **4.62** | **6.16** | **0.965** |
| Varian A | `5e-4` | 128 | 0.2 | 5.05 | 6.66 | 0.959 |
| Varian B | `1e-3` | 256 | 0.1 | 4.90 | 6.75 | 0.958 |

Konfigurasi default (`lr=1e-3`, `temporal_dim=128`, `dropout=0.2`) memberikan MAE terendah (`4.62%`) dan R² tertinggi (`0.965`), sehingga dipakai seragam untuk evaluasi 3-seed ketiga backbone.

## 6. Ablation Study

> Hasil ablation pada bagian ini berasal dari sesi simulasi Sprint 1; hasil ini hanya
> riwayat/pengembangan komponen dan tidak menggantikan ablation pada data kamera Sprint 2 di §11.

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

## 7. Perbandingan Tiga Model (3 Seed, Simulasi, Conv1D)

Konfigurasi seragam: `frozen`, `mlp`, `conv1d` (`temporal_dim=128`), `lr=1e-3`, `dropout=0.2`, `epochs=20`, `batch_size=32`, `img_size=128`.

| Model | Seed 1 MAE | Seed 2 MAE | Seed 3 MAE | MAE Mean ± SD (%) | RMSE Mean (%) | R² Mean |
|---|---|---|---|---|---|---|
| **ResNet18** | 5.74 | 4.53 | 3.75 | **4.67 ± 1.00** | **6.23** | **0.963** |
| **MobileNetV3-Large** | 4.62 | 5.02 | 5.48 | **5.04 ± 0.43** | 6.67 | 0.959 |
| **EfficientNet-B0** | 5.44 | 5.05 | 5.69 | **5.39 ± 0.32** | 6.95 | 0.955 |

### Perbandingan dengan baseline dan avg-pool (Seed 1, lama)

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

| Model | Param Total | Param Terlatih | ONNX Graph (KB) | ONNX Total (.onnx + .data) | Latency Mean (ms, 3 seed) |
|---|---|---|---|---|---|
| ResNet18 | 11,439,681 | 263,169 | 129.92 | 44,794.17 KB (~43.7 MB) | 537.0 |
| **MobileNetV3-Large** | **3,407,153** | 435,201 | 431.37 | **13,689.21 KB (~13.4 MB)** | 402.6 |
| EfficientNet-B0 | 4,565,629 | 558,081 | 759.09 | 18,507.09 KB (~18.1 MB) | **304.6** |

*Catatan: PyTorch ONNX exporter menyimpan bobot eksternal pada berkas `.onnx.data`, sehingga ukuran implementasi dihitung dari total `.onnx` + `.onnx.data`.*

## 9. Pemilihan Model Terbaik

Berdasarkan hasil pada sesi simulasi (`t17_20261104_111608`):
- **ResNet18** memperoleh rata-rata MAE terbaik (`4.67 ± 1.00%`), namun memiliki variansi antar-seed tertinggi (`SD = 1.00%`), latensi paling lambat (`537.0 ms`), dan ukuran ONNX terbesar (`~43.7 MB`).
- **MobileNetV3-Large** memberikan keseimbangan terbaik antara akurasi (`5.04 ± 0.43%` MAE, `R² = 0.959`), kestabilan, dan ukuran model terkecil (`~13.4 MB`).
- **EfficientNet-B0** paling stabil antar-seed (`SD = 0.32%`) dan tercepat saat inferensi (`304.6 ms`).

Kandidat utama untuk laptop meja adalah **MobileNetV3-Large** (atau **ResNet18** jika memprioritaskan MAE rata-rata terendah). Penetapan model final akan diverifikasi ulang menggunakan data kamera resmi (`data/`) dengan `src.common.evaluate` setelah data kamera tim tersedia.

## 10. Kesimpulan

1. Mengganti temporal average pooling dengan **Temporal Conv1D (Opsi A)** di atas sekuens fitur `(B, 10, D)` menyelesaikan masalah prediksi kolaps dan meningkatkan `R²` dari negatif (`−0.14` s.d. `−0.02`) menjadi `0.955–0.963` serta menurunkan MAE dari `~28–30%` menjadi `4.67–5.39%`.
2. Pada uji ablasi, `mlp` head (`4.62%` MAE) mengungguli `linear` head (`5.75%`), dan `partial` fine-tuning menurunkan MAE lebih lanjut ke `3.23%` namun memakan waktu ~130 menit di CPU.
3. Hasil §2–§10 berasal dari simulasi Sprint 1; validasi pada kamera Sprint 2 dan keterbatasan hash dibahas terpisah di §11.

## 11. Sprint 2 — Verifikasi pada Data Sprint 1

> **STATUS: WIP — belum memenuhi DoD A dan belum menjadi hasil final.** Berkas mentah lokal
> cocok dengan hash acuan `ac4b9ac3fc7d10f3063967af0dcc35b4`, tetapi loader yang menghasilkan
> angka di bawah belum mengikuti seluruh protokol Sprint 1: loader ini membuang 1 detik dan
> memakai grup per baris kondisi, sedangkan acuan Sprint 1 memakai jendela detik 2–5 dan split
> per ulangan. Semua angka bagian ini bersifat sementara dan harus dihitung ulang setelah loader
> diselaraskan. Data uji tidak dievaluasi.

Run berikut memakai sesi kamera yang sudah ada di manifest tim (`data/sesi-20261120-095538`),
tanpa pengambilan data ulang. Konfigurasi: MobileNetV3-Large pretrained, `frozen`,
Temporal Conv1D-128, MLP, `lr=1e-3`, dropout `0.2`, 20 epoch, batch 32.

### Konfigurasi akhir — 3 seed, S0 dan S1

S0 mencakup semua klip validasi. S1 mengecualikan klip duty 0 dengan putaran sisa sesuai flag
yang diturunkan dari kunci aktuator (PWM sebelumnya ≥64); 26 klip dikeluarkan pada tiap seed.
S1 dihitung ulang dari prediksi validasi yang telah tersimpan, tanpa melatih ulang model.

| Seed | S0 MAE (%) | S0 RMSE (%) | S0 R² | S1 MAE (%) | S1 RMSE (%) | S1 R² |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 8.6229 | 12.6295 | 0.8471 | 8.4621 | 12.4921 | 0.8020 |
| 2 | 8.7825 | 12.8223 | 0.8424 | 8.5969 | 12.6706 | 0.7963 |
| 3 | 8.8822 | 13.2146 | 0.8326 | 8.4801 | 12.6906 | 0.7957 |
| **Rerata ± SD sampel** | **8.7625 ± 0.1308** | **12.8888 ± 0.2982** | **0.8407 ± 0.0074** | **8.5131 ± 0.0732** | **12.6178 ± 0.1093** | **0.7980 ± 0.0035** |

**Kesimpulan:** S1 menurunkan MAE rerata `0.2495` poin dibanding S0; S0 tetap dilaporkan
sebagai metrik seluruh validasi. Pemilihan lintas-model belum dilakukan karena hash antar-anggota
belum sama.

### Ablation regresi (T0) vs klasifikasi taraf (T1), seed 1

T1 memakai sembilan taraf PWM (`0, 32, 64, 96, 128, 160, 192, 224, 255`) dan classifier
di atas fitur MobileNetV3-Large yang sama. Metrik regresi ekuivalen T1 diperoleh dengan
mengubah prediksi kelas kembali ke duty persen.

| Varian | Akurasi | F1-macro | MAE (%) | RMSE (%) | R² |
|---|---:|---:|---:|---:|---:|
| T0 — regresi duty | — | — | 8.6229 | 12.6295 | 0.8471 |
| T1 — klasifikasi 9 taraf | 0.4375 | 0.4298 | 10.3337 | 16.1857 | 0.7488 |

Kebingungan taraf tinggi T1: dari 21 sampel duty 224, 4 diprediksi 224 dan 14 diprediksi
255; dari 20 sampel duty 255, 13 diprediksi 255 dan 4 diprediksi 224.

**Kesimpulan:** T0 menghasilkan MAE lebih rendah daripada T1 pada seed 1 (`8.6229` vs
`10.3337`); T1 juga masih menunjukkan kebingungan 224↔255. T0 dipertahankan sebagai kandidat,
bukan dinyatakan pemenang lintas-model.

### Integritas data, ONNX, dan batas berlaku

- Loader menemukan 981 klip latih, 208 validasi, dan 201 uji dari sesi yang tersedia.
- Hash hasil hitung setelah daftar path MANIFEST diselaraskan dengan MANIFEST Sprint 1:
  `ac4b9ac3fc7d10f3063967af0dcc35b4`. Hash ini membuktikan kesamaan daftar/berkas mentah,
  bukan kesamaan praproses atau split.
- `results/123450103/metrics.json` menyimpan prediksi validasi seed 3 (`n_val=208`,
  `n_test=0`); karena mismatch protokol di atas, metriknya belum menjadi hasil final DoD A.
  Tidak ada inferensi data uji dan tidak ada `--final`.
- Ekspor ONNX MobileNet tervalidasi sebelumnya; ukuran `.onnx` + `.data` sekitar 13.37 MB.
  Latensi yang tercatat seed 3 (`8732.21 ms`) menyimpang jauh dari seed 2 (`243.36 ms`), jadi
  perlu diverifikasi sebelum dipakai memilih B-min.
