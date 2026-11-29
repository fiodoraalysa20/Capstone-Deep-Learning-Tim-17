# Catatan Model 123450051 (Jalur CNN: Spatio-Temporal 3D-CNN)

## 1. Arsitektur Model
- **Tipe Jaringan:** Spatio-Temporal 3D Convolutional Neural Network (`VideoKipasCNN3D`).
- **Masukan:** Urutan 10 frame citra ROI daerah kipas berukuran `64×64` grayscale (10 fps = 1 detik), representasi luar `(B, 10, 64, 64)` yang diperluas menjadi `(B, 1, 10, 64, 64)` (`batch × 1 kanal × 10 frame temporal × 64 tinggi × 64 lebar`).
- **Ekstraktor Spatio-Temporal:** 3 lapis `nn.Conv3d` (`16 → 32 → 64` filter, kernel `3×3×3`, `padding=1`), fungsi aktivasi `ReLU`, `MaxPool3d` (`(1, 2, 2)` dan `(2, 2, 2)`), serta `AdaptiveAvgPool3d((1, 1, 1))` untuk meringkas fitur spasial dan temporal tanpa meratakan input mentah ke MLP.
- **Keluaran:** Dense Regression Head (`Linear(64, 32)` -> `ReLU` -> `Linear(32, 1)`) menghasilkan prediksi regresi kontinu satu nilai per klip pada skala `0–100%` duty PWM (tanpa `softmax`/`argmax`).

## 2. Alasan Desain & Hiperparameter
- **Optimizer:** `Adam` (`lr = 1e-3`).
- **Fungsi Loss:** `L1Loss` (MAE), selaras langsung dengan metrik utama evaluasi tim (`MAE % duty`).
- **Hiperparameter Awal:** `epochs = 10`, `batch_size = 8`, perangkat target `cpu laptop`.
- **Alasan Menolak Alternatif:** Pendekatan 2D-CNN dengan perataan fitur lintas frame sebelum pemodelan gerak ditolak karena menghilangkan urutan fase perputaran bilah kipas antar-frame. Pendekatan *fallback* fitur sensor 2D juga dihapus karena jalur CNN khusus memodelkan masukan video `(N, 10, 64, 64)`.

## 3. Regularisasi & Pencegahan Kebocoran Data
1. **Standardisasi Berbasis Data Latih:** Rata-rata ($\mu$) dan simpangan baku ($\sigma$) piksel dihitung murni dari `X_train` lalu diterapkan ke `X_val` dan `X_test`.
2. **Pembagian Berbasis Ulangan (`data.muat()`):** Menggunakan partisi resmi dari `src.protokol.data` tanpa membuat *split* terpisah.
3. **Global Average Pooling 3D (`AdaptiveAvgPool3d`):** Meringkas peta fitur spasial-temporal menjadi vektor 64 dimensi untuk menekan jumlah parameter dan risiko *overfitting*.

## 4. Status Hasil Sprint 1 & Kendala Aktual
- **Status Eksekusi Perintah Resmi (`python models/123450051/run.py --seed 1`):** **Terblokir (Belum Selesai)**.
- **Temuan Audit Data:** Berkas pada direktori `data/` aktif saat ini (`data/MANIFEST.json`, hash `944ea9407b6856044eb5b87e085d8831c7f1ae465a5b1ba4d7eb4b4f7f632431`) masih berasal dari paket rekaman sensor harian Tim 0 (`aktuator.csv`, `daya.csv`, `digital.csv`, `imu.csv`, `lingkungan.csv`) dan belum menyertakan `label.csv`, `kamera_index.csv`, maupun berkas citra video Tim 17.
- **Koreksi Catatan Sebelumnya:** Angka `val_mae = 10.436667` yang sempat tercatat pada `metrics.json` awal berasal dari jalur *fallback* sensor 2D sebelum audit dan **tidak diklaim** sebagai hasil evaluasi video 3D-CNN. Jalur simulasi juga tidak dipakai untuk mengklaim DoD Sprint 1 selesai.

## 5. Rencana Sprint 2 (Backlog)
1. Menjalankan `python models/123450051/run.py --seed 1` segera setelah dataset primer video Tim 17 `(N, 10, 64, 64)` tersedia di `data/` dan membandingkan `val_mae` terhadap *baseline* non-DL (`src/common/baseline.py`) pada *split* identik.
2. Mengevaluasi konsistensi performa pada 3 *seed* (`seed 1`, `seed 2`, `seed 3`) untuk melaporkan rerata ± simpangan baku.
3. Melakukan *ablation study* terukur (penambahan `BatchNorm3d`, penjadwalan *learning rate*, dan evaluasi per taraf `light_level` 128 vs 255).
