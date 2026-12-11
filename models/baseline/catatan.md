# Catatan Pembanding Non-Deep Learning (Analis Tim 17 — Sprint 2)

## 1. Spesifikasi Pembanding Non-DL
- **Skrip:** `models/baseline/run.py` (`python models/baseline/run.py --seed <1|2|3>`)
- **Algoritma:** Regresi Ridge terregularisasi ($\lambda = 1.0$) dengan pembobotan taraf seimbang dan normalisasi fitur dari `X_train` saja (`n_val = 208` untuk `S0`, `n_val = 200` untuk `S1`, tanpa `--final`).
- **Perangkat:** `cpu laptop` (waktu inferensi & pelatihan fitur < 2,2 detik per run).

## 2. Ablation Fitur Non-DL: `N0` vs `N1` (`seed = 1`)
| Varian | Deskripsi Fitur | Jumlah Fitur | S0 `val_mae` (% duty) | S0 `val_rmse` | S0 `val_r2` | S1 `val_mae` (% duty) |
|---|---|---|---|---|---|---|
| **N0** | Energi beda-bingkai $\Delta I$ saja (mean, std, max, abs) | 5 | 23.095884 | 28.649837 | 0.213098 | 23.515318 |
| **N1 (Pemenang)** | `N0` + $\log(\text{energi})$, simpangan temporal piksel, gradien tekstur spasial ($\nabla_x, \nabla_y$), & rasio gerak/tekstur | 16 | 14.667736 | 18.718149 | 0.664106 | 14.833238 |

**Kesimpulan satu kalimat:** Penambahan fitur log-energi, simpangan temporal per piksel, dan rasio energi gerak terhadap tekstur spasial pada `N1` menurunkan `val_mae` sebesar `8,43` poin dibanding `N0` (`14.67%` vs `23.10%` duty) karena menormalkan perbedaan kontras pencahayaan lampu (`0` vs `255`).

## 3. Evaluasi Konfigurasi Akhir Non-DL (`N1`, `seed = 1, 2, 3`, tanpa `--final`)
| Seed | S0 `val_mae` (% duty) | S0 `val_rmse` | S0 `val_r2` | S1 `val_mae` (% duty) | S1 `val_rmse` | S1 `val_r2` |
|---|---|---|---|---|---|---|
| `seed 1` | 14.667736 | 18.718149 | 0.664106 | 14.833238 | 18.868572 | 0.637419 |
| `seed 2` | 14.880569 | 18.972424 | 0.654918 | 14.915070 | 19.003887 | 0.632200 |
| `seed 3` | 15.120115 | 19.180870 | 0.647294 | 15.290936 | 19.334433 | 0.619294 |
| **Rerata ± SD** | **14.889473 ± 0.226321** | **18.957148 ± 0.231738** | **0.655439 ± 0.008418** | **15.013081 ± 0.244083** | **19.068964 ± 0.239647** | **0.629638 ± 0.009327** |

## 4. Peran sebagai Batas Bawah (*Baseline*) Tim
- Angka rerata 3 *seed* **`val_mae = 14.889473 ± 0.226321` % duty** (`val_rmse = 18.957148 ± 0.231738`, `val_r2 = 0.655439 ± 0.008418`) ditetapkan sebagai tolok ukur batas bawah resmi Sprint 2 bagi seluruh jalur *deep learning* (CNN, TL, RNN, AE) pada split validasi yang sama (`n_val = 208`).
- Tabel komparasi lintas jalur lengkap telah diperbarui pada `reports/hasil_komparasi.md` dan `reports/individu/123450051.md`.
