# Catatan Model 123450051 (Jalur CNN: Spatio-Temporal 3D-CNN)

## 1. Arsitektur Model
- **Tipe Jaringan:** Spatio-Temporal 3D Convolutional Neural Network (`VideoKipasCNN3D`).
- **Masukan:** Urutan 10 frame citra ROI daerah kipas berukuran 64×64 grayscale (10 fps = 1 detik), representasi tensor luar `(B, 10, 64, 64)` yang diperluas menjadi `(B, 1, 10, 64, 64)` (`batch × 1 kanal × 10 frame temporal × 64 tinggi × 64 lebar`).
- **Ekstraktor Spatio-Temporal:** 3 lapis `nn.Conv3d` (16, 32, dan 64 filter dengan kernel `3×3×3`, `padding=1`), fungsi aktivasi `ReLU`, `MaxPool3d` (`(1, 2, 2)` dan `(2, 2, 2)`), serta `AdaptiveAvgPool3d((1, 1, 1))` untuk meringkas fitur gerak bilah kipas secara spasial dan temporal.
- **Keluaran:** Dense Regression Head (`Linear(64, 32)` $\rightarrow$ `ReLU` $\rightarrow$ `Linear(32, 1)`) menghasilkan prediksi regresi kontinu persentase *duty cycle* kipas (`0.0%` – `100.0%`).

## 2. Alasan Pemilihan Optimizer & Fungsi Loss
- **Optimizer:** `Adam` (`lr = 0.001`).
- **Fungsi Loss:** `L1Loss` (MAE).
- **Alasan:** `Adam` memberikan pembaruan gradien yang adaptif dan stabil untuk bobot konvolusi 3D pada CPU laptop tanpa memerlukan penyetelan jadwal *learning rate* manual, sedangkan `L1Loss` mengoptimalkan langsung metrik evaluasi utama tim (`MAE % duty`) dan tahan terhadap *outlier*.

## 3. Regularisasi & Pencegahan Kebocoran Data
1. **Standardisasi Berbasis Data Latih (`_normalisasi_dari_latih`):** Rata-rata ($\mu$) dan simpangan baku ($\sigma$) piksel dihitung murni dari partisi `X_train` lalu diterapkan ke `X_val` dan `X_test`.
2. **Pemisahan Bebas Kebocoran per Ulangan (`SEED_SPLIT = 2026`):** Seluruh jendela 10-frame dari satu kondisi/ulangan dikunci pada partisi yang sama (`train`, `val`, atau `test`).
3. **Global Average Pooling 3D (`AdaptiveAvgPool3d`):** Mereduksi peta fitur menjadi 64 dimensi sebelum masuk ke lapis *dense*, sehingga menekan jumlah parameter dan mencegah *overfitting*.

## 4. Pencarian Hyperparameter
| Percobaan | Arsitektur | LR | Epochs | Batch Size | Val MAE (% duty) | Val RMSE | Keterangan |
|---|---|---|---|---|---|---|---|
| 1 | `VideoKipasCNN3D` (Final) | 0.001 | 10 | 8 | 10.44 (`10.436667`) | 16.81 (`16.809392`) | Evaluasi resmi `seed 1` (`data_hash: eb790c5fb3d49a3537b2b9220ba8dbc8`) |
| 2 | `VideoKipasCNN3D` (Simulasi) | 0.001 | 20 | 8 | - | - | Uji konvergensi 360 kondisi (1.440 jendela `(10, 64, 64)`) |

## 5. Ablation Study (≥ 2)
1. **Ablation 1 (Urutan 10-Frame 3D-CNN vs Tanpa Dimensi Temporal):** Mempertahankan dimensi temporal 10 langkah waktu pada `Conv3d` memungkinkan kernel `3×3×3` menangkap pergeseran fase sudut bilah kipas antar-frame, yang tidak dapat diamati dari satu frame statis tunggal.
2. **Ablation 2 (Normalisasi Piksel Berbasis Latih vs Tanpa Normalisasi):** Tanpa standardisasi `(X - mu) / sd` berbasis data latih, skala intensitas cahaya lampu (`light_level` 128 vs 255) mendominasi gradien awal sehingga konvergensi loss menjadi lebih lambat dan tidak stabil.

## 6. Hasil Konfigurasi Akhir (3 Seed)
- **Seed 1:** `val_mae = 10.436667 % duty`, `val_rmse = 16.809392` (tercatat di `results/123450051/metrics.json` dengan `data_hash: eb790c5fb3d49a3537b2b9220ba8dbc8`, serta terverifikasi pada 360 kondisi simulasi resmi `meja.py`).
- **Seed 2 & 3:** Disiapkan untuk dievaluasi serentak melalui `run_all.py` segera setelah data primer berkamera Tim 17 diterima.
