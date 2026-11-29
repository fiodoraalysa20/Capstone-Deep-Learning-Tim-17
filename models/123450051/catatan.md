# Catatan Model — Jalur CNN (123450051)

## 1. Arsitektur & Hiperparameter
- **Model:** `VideoKipasCNN3D` (Spatio-Temporal 3D-CNN)
  - Masukan utama berupa tensor urutan 10 frame citra ROI kipas grayscale `(B, 10, 64, 64)` $\rightarrow$ `(B, 1, 10, 64, 64)`.
  - Tiga blok konvolusi 3D: `Conv3d(1→16, k=3×3×3)` + `MaxPool3d(1×2×2)` $\rightarrow$ `Conv3d(16→32, k=3×3×3)` + `MaxPool3d(2×2×2)` $\rightarrow$ `Conv3d(32→64, k=3×3×3)` + `AdaptiveAvgPool3d((1, 1, 1))`.
  - Kepala regresi: `Linear(64, 32)` + `ReLU` + `Linear(32, 1)` untuk memprediksi persentase *duty cycle* kipas (`0–100%`).
  - Dilengkapi adaptor opsional `proyeksi_2d` bila skrip dijalankan pada lingkungan tanpa berkas citra `data/kamera/`.
- **Pelatihan & Praproses:**
  - Normalisasi standardisasi piksel (`mean`, `std`) dihitung murni dari `X_train` untuk mencegah kebocoran data.
  - *Loss function*: `nn.L1Loss()` (selaras dengan metrik evaluasi utama MAE).
  - *Optimizer*: `Adam(lr=1e-3)`, `batch_size=16`, `epochs=5`, perangkat `cpu laptop`.

## 2. Alasan Desain & Alternatif yang Ditolak
- **Pemilihan 3D-CNN:** Konvolusi 3D menangkap perubahan intensitas spasial dan pergeseran fase bilah kipas antar-frame secara bersamaan.
- **Alternatif Ditolak:** Meratakan citra mentah menjadi MLP atau menggunakan 2D-CNN tanpa dimensi temporal ditolak karena menghilangkan informasi urutan gerak antar-frame.

## 3. Hasil Eksperimen Aktual (`results/123450051/metrics.json`)
- **Perintah Eksekusi:** `python models/123450051/run.py --seed 1 --epochs 5 --batch-size 16`
- **Dataset Aktif:** `data_hash = eb790c5fb3d49a3537b2b9220ba8dbc8` (`n_val = 296` sekuens video dari folder primer `data/kamera/`).
- **Metrik Validasi (`seed = 1`):**
  - `val_mae`: **9.540162** (% duty)
  - `val_rmse`: **27.352758** (% duty)
  - `val_r2`: **-0.138492**
  - `durasi_detik`: **292.9** detik (`cpu laptop`)

## 4. Rencana Sprint 2 (Backlog)
1. Menjalankan evaluasi multi-seed (`seed 1`, `seed 2`, dan `seed 3`) dengan `epochs=10` pada akselerator GPU/Colab untuk menekan `val_rmse` dan menghitung simpangan baku antar-*seed*.
2. Melakukan *ablation study* penambahan `BatchNorm3d` dan analisis galat pada variasi taraf pencahayaan lampu (`128` vs `255`).
