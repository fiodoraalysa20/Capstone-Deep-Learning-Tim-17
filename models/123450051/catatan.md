# Catatan Model — Jalur CNN (123450051)

## 1. Penyempurnaan Komponen Sprint 2
- **Arsitektur (`VideoKipasCNN3D` v2):**
  - Menambahkan lapisan `nn.BatchNorm3d` pada ketiga blok konvolusi 3D (`1→16`, `16→32`, `32→64`, kernel `3×3×3`) serta `nn.Dropout(0.2)` sebelum lapisan keluaran untuk menstabilkan distribusi aktivasi spatio-temporal dari temuan Sprint 1.
  - Masukan berupa tensor urutan 10 frame citra ROI kipas grayscale `64×64` `(B, 10, 64, 64)` $\rightarrow$ `(B, 1, 10, 64, 64)` dari `data/kamera/` (`n_val = 208` pada sesi terbaru).
- **Pelatihan & Praproses:**
  - Normalisasi standardisasi piksel (`mean`, `std`) dihitung murni dari `X_train` tanpa kebocoran data.
  - *Optimizer*: `Adam(lr=1e-3)`, `batch_size=16`, `epochs=10`, perangkat `cpu laptop`.

## 2. Ablation Study Sprint 2 (`seed = 1`)

### Ablation 1: Regresi Duty (`T0`) vs Klasifikasi 9 Taraf PWM (`T1`)
| Varian | Deskripsi | val_mae (% duty) | val_rmse | val_r2 | Akurasi / F1-macro | Kebingungan 224 vs 255 |
|---|---|---|---|---|---|---|
| **T0 (Pemenang)** | Regresi kontinu (`L1Loss`) | 17.929276 | 22.666607 | 0.507451 | — | — (kontinu) |
| **T1** | Klasifikasi 9 kelas (`CrossEntropyLoss`) | 15.708899 | 21.895845 | 0.540379 | 32.21% / 0.2515 | 21/21 sampel `224` terprediksi `255` (0 tepat); 17/20 sampel `255` tepat |

**Kesimpulan satu kalimat:** Regresi kontinu (`T0`) dipertahankan sebagai konfigurasi akhir sesuai kontrak tugas karena pada laju 10 fps klasifikasi diskrit (`T1`) mengalami *aliasing* visual total antara taraf PWM `224` dan `255` (seluruh 21 klip `224` salah diklasifikasikan sebagai `255`).

### Ablation 2: Evaluasi Semua Klip Validasi (`S0`) vs Tanpa Putaran Sisa (`S1`)
| Varian | Deskripsi | Jumlah Klip (`n_val`) | val_mae (% duty) | val_rmse | val_r2 |
|---|---|---|---|---|---|
| **S0** | Semua klip validasi (termasuk 8 klip `duty=0` berputar sisa) | 208 | 17.929276 | 22.666607 | 0.507451 |
| **S1** | Tanpa klip `duty=0` berputar sisa (`ambang_gerak = 0.460687`) | 200 | 18.433825 | 23.081390 | 0.457436 |

**Kesimpulan satu kalimat:** Menyaring 8 klip `duty=0` yang masih berputar sisa karena inersia (`S1`) sedikit menaikkan `val_mae` sebesar `+0.50` poin dibanding `S0` karena proporsi sampel putaran tinggi (*aliasing*) pada himpunan validasi meningkat.

## 3. Evaluasi Konfigurasi Akhir Multi-Seed (`seed = 1, 2, 3`, tanpa `--final`)
| Seed | S0 val_mae | S0 val_rmse | S0 val_r2 | S1 val_mae | MAE khusus `duty 255` | Rerata Prediksi `duty 255` (%) | Durasi (s) |
|---|---|---|---|---|---|---|---|
| `seed 1` | 17.929276 | 22.666607 | 0.507451 | 18.433825 | 2.690169 | 97.3098 | 444.4 |
| `seed 2` | 15.693405 | 19.894480 | 0.620561 | 16.058016 | 37.045841 | 62.9542 | 375.8 |
| `seed 3` | 30.501423 | 36.111736 | -0.250182 | 31.658516 | 60.457733 | 39.5423 | 383.2 |
| **Rerata ± SD** | **21.374701 ± 7.982642** | **26.224274 ± 8.674249** | **0.292610 ± 0.473462** | **22.050119 ± 8.405480** | **33.397914 ± 29.056039** | **66.6021** | — |
