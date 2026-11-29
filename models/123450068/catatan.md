# Catatan Model 123450068

## Arsitektur Model

Model menggunakan CNN Autoencoder untuk memproses urutan video.
Sepuluh frame RGB digabung menjadi 30 channel input. Encoder CNN
mengekstraksi fitur, decoder merekonstruksi frame, dan regression head
memprediksi nilai PWM.
Model menggunakan Conv2D, bukan 3D CNN.

## Alasan Optimizer

Optimizer yang digunakan adalah Adam dengan learning rate awal 0.001.
Adam dipilih karena memiliki mekanisme adaptive learning rate yang
membantu proses optimasi parameter model.

## Regularisasi

Model menggunakan loss gabungan:
- Loss regresi: MSE prediksi PWM.
- Loss rekonstruksi: MSE hasil rekonstruksi frame.

Rumus:
L = L_regresi + lambda * L_rekonstruksi

Early stopping dengan patience 2 digunakan untuk menghentikan pelatihan
ketika validation loss tidak membaik.

## Pencarian Hyperparameter

| Eksperimen | Learning Rate | Bobot Rekonstruksi | Val MAE | Val RMSE | Val R2 |
|---|---:|---:|---:|---:|---:|
| Baseline | 0.001 | 0.1 | 71.1180 | 82.3224 | 0.003139 |
| Tuning LR | 0.0001 | 0.1 | 71.1953 | 82.2692 | 0.004428 |
| Ablation | 0.001 | 0.5 | 71.5619 | 82.3122 | 0.003386 |
| Ablation | 0.001 | 0.0 | 71.1210 | 82.3582 | 0.002271 |

Konfigurasi akhir sementara menggunakan learning rate 0.0001 dan
bobot rekonstruksi 0.1 berdasarkan validation RMSE dan R2.
## Ablation (2 Eksperimen)

Learning rate dipertahankan pada 0.001 dan bobot rekonstruksi diubah.

| Bobot Rekonstruksi | Test MAE | Test RMSE | Test R2 |
|---:|---:|---:|---:|
| 0.5 | 71.7985 | 82.6844 | -0.005646 |
| 0.0 | 71.1825 | 82.4520 | -0.000001 |

Bobot rekonstruksi 0.0 menghasilkan metrik test lebih baik daripada
0.5 pada eksperimen ini.

## Hasil 3 Seed Konfigurasi Akhir

Konfigurasi:
- Learning rate: 0.0001
- Bobot rekonstruksi: 0.1
- Epoch maksimum: 5

| Seed | Test MAE | Test RMSE | Test R2 |
|---:|---:|---:|---:|
| 1 | 71.3440 | 82.4655 | -0.000329 |
| 2 | 71.0649 | 82.4486 | 0.000081 |
| 3 | 71.1489 | 82.4347 | 0.000417 |
| Mean | 71.1859 | 82.4496 | 0.000056 |
| Std sampel | 0.1432 | 0.0154 | 0.000374 |
## Kesimpulan

Hasil tiga seed menunjukkan variasi performa yang relatif kecil.
Namun, nilai R2 masih mendekati nol sehingga model belum menunjukkan
kemampuan prediksi PWM yang kuat.

Eksperimen masih terbatas pada lima epoch dan beberapa konfigurasi
hyperparameter. Peningkatan model dan preprocessing masih diperlukan.
