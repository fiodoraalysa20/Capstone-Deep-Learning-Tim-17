# Laporan Eksperimen Video - 123450068

## 1. Konfigurasi Model

- Model: CNN Autoencoder
- Input: 10 frame RGB
- Optimizer: Adam
- Loss regresi: MSE
- Loss rekonstruksi: MSE
- Epoch maksimum: 5
- Early stopping: patience 2
- Perangkat: CPU

## 2. Hasil Hyperparameter Tuning

| Eksperimen | Learning Rate | Bobot Rekonstruksi | Val MAE | Val RMSE | Val R2 |
|---|---:|---:|---:|---:|---:|
| Baseline | 0.001 | 0.1 | 71.1180 | 82.3224 | 0.003139 |
| Tuning LR | 0.0001 | 0.1 | 71.1953 | 82.2692 | 0.004428 |

Learning rate 0.0001 dipilih sebagai konfigurasi akhir berdasarkan
validation RMSE yang lebih rendah dan R2 yang lebih tinggi.

## 3. Hasil Ablation Study

| Bobot Rekonstruksi | Test MAE | Test RMSE | Test R2 |
|---:|---:|---:|---:|
| 0.5 | 71.7985 | 82.6844 | -0.005646 |
| 0.0 | 71.1825 | 82.4520 | -0.000001 |

Ablation dilakukan dengan mengubah bobot loss rekonstruksi.
Pada pengujian ini, bobot 0.0 menghasilkan hasil test lebih baik
daripada bobot 0.5.

## 4. Evaluasi Tiga Seed

Konfigurasi akhir:
- Learning rate: 0.0001
- Bobot rekonstruksi: 0.1
- Seed: 1, 2, 3

| Seed | Test MAE | Test RMSE | Test R2 |
|---:|---:|---:|---:|
| 1 | 71.3440 | 82.4655 | -0.000329 |
| 2 | 71.0649 | 82.4486 | 0.000081 |
| 3 | 71.1489 | 82.4347 | 0.000417 |
| Mean | 71.1859 | 82.4496 | 0.000056 |
| Std sampel | 0.1432 | 0.0154 | 0.000374 |

## 5. Kesimpulan

Hasil tiga seed menunjukkan variasi performa yang relatif kecil.
Meskipun demikian, nilai R2 masih mendekati nol. Model belum
menunjukkan kemampuan prediksi PWM yang kuat.

Hasil eksperimen ini menjadi dasar evaluasi dan pengembangan model
selanjutnya. Peningkatan preprocessing, arsitektur, dan strategi
pelatihan masih diperlukan.
