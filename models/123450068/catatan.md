# Catatan Eksperimen Model — NIM 123450068

## 1. Arsitektur Model

Model menggunakan CNN Autoencoder untuk memproses urutan video.
Sepuluh frame RGB digabung menjadi 30 channel input. Encoder CNN
mengekstraksi fitur, decoder merekonstruksi frame, dan regression head
memprediksi nilai PWM kipas.

Model menggunakan Conv2D, bukan 3D CNN.

## 2. Optimizer dan Regularisasi

Optimizer yang digunakan adalah Adam.

Loss gabungan:
- Loss regresi: MSE prediksi PWM.
- Loss rekonstruksi: MSE hasil rekonstruksi frame.

Rumus:

L = L_regresi + lambda * L_rekonstruksi

Early stopping menggunakan patience 2. Jumlah epoch maksimum adalah 5.

## 3. Ablation Study

Ablation dilakukan dengan seed 1 dan learning rate 0.001.
Perubahan dilakukan pada bobot loss rekonstruksi, sedangkan konfigurasi
lain dipertahankan.

| Eksperimen | Bobot Rekonstruksi | Val MAE | Val RMSE | Val R2 |
|---|---:|---:|---:|---:|
| Baseline | 0.1 | 71.1180 | 82.3224 | 0.003139 |
| Ablation 1 | 0.0 | 71.1210 | 82.3582 | 0.002271 |
| Ablation 2 | 0.5 | 71.0379 | 82.1874 | 0.006407 |

Kesimpulan:
Bobot rekonstruksi 0.5 memberikan hasil validasi terbaik pada eksperimen
ini, meskipun peningkatannya relatif kecil. Hal ini menunjukkan bahwa
kontribusi loss rekonstruksi perlu diuji lebih lanjut.

## 4. Konfigurasi Akhir dan Pengujian Tiga Seed

Konfigurasi yang digunakan:
- Learning rate: 0.0001
- Bobot rekonstruksi: 0.1
- Epoch maksimum: 5
- Seed: 1, 2, dan 3

| Seed | Val MAE | Val RMSE | Val R2 |
|---:|---:|---:|---:|
| 1 | 71.1953 | 82.2692 | 0.004428 |
| 2 | 71.0506 | 82.4259 | 0.000630 |
| 3 | 71.0658 | 82.3286 | 0.002990 |
| Mean | 71.1039 | 82.3412 | 0.002683 |
| Std | 0.0795 | 0.0792 | 0.001921 |

## 5. Kesimpulan

Hasil ablation menunjukkan bahwa perubahan bobot rekonstruksi menghasilkan
perbedaan performa yang relatif kecil. Konfigurasi akhir memiliki hasil
validasi yang cukup konsisten pada tiga seed.

Namun, nilai R2 masih mendekati nol. Model belum menunjukkan kemampuan
prediksi duty PWM yang kuat. Evaluasi data uji tidak dilakukan pada Sprint 2
sesuai protokol evaluasi tim.
