# Hasil komparasi (Sprint 2 — Data Validasi Kamera `n_val = 208`)

| NIM | Model | seed | val_rmse | val_mae | val_r2 | test_score | durasi (s) | perangkat |
|---|---|---|---|---|---|---|---|---|
| **baseline (batas bawah)** | **non-dl ridge N1 (3-seed)** | **1, 2, 3** | **18.9571 ± 0.2317** | **14.8895 ± 0.2263** | **0.6554 ± 0.0084** | — | 2.1 | cpu laptop |
| baseline (seed 1) | non-dl ridge N1 | 1 | 18.7181 | 14.6677 | 0.6641 | — | 2.1 | cpu laptop |
| **123450051 (3-seed)** | **cnn (VideoKipasCNN3D v2)** | **1, 2, 3** | **26.2243 ± 8.6742** | **21.3747 ± 7.9826** | **0.2926 ± 0.4735** | — | 401.1 | cpu laptop |
| 123450051 (seed 1) | cnn (VideoKipasCNN3D v2) | 1 | 22.6666 | 17.9293 | 0.5075 | — | 444.4 | cpu laptop |
| 123450068 | ae *(Sprint 1)* | 1 | 78.2137 | 78.2134 | — | — | 17 | cpu laptop |
| 123450103 | tl *(Sprint 1)* | 1 | 78.2137 | 78.2134 | — | — | 15 | cpu laptop |
| 123450106 | rnn *(Sprint 1)* | 1 | 78.2137 | 78.2134 | — | — | 15 | cpu laptop |
