# DoD B — Pemilihan Model dan Artefak Inferensi

## Model kandidat
Transfer Learning MobileNetV3 Large, frozen backbone, temporal Conv1D, dan MLP head.

## Hasil validasi
Berdasarkan eksperimen anggota 123450103 pada data sesi 20261120:

| Seed | MAE validasi | RMSE validasi | R2 |
|---|---:|---:|---:|
| 2 | 8.782543 | 12.822326 | 0.842380 |
| 3 | 8.882157 | 13.214624 | 0.832588 |

Jumlah data validasi: 208.

## Ukuran artefak
Artefak MobileNetV3 Large terdiri dari:
- model_mobilenet_v3_large.onnx: 441.769 byte
- model_mobilenet_v3_large.onnx.data: 13.576.032 byte
- Total: 13.673,63 KB.

File ONNX dan bobot eksternalnya harus disimpan bersama.

## Latensi
Catatan eksperimen:
- Seed 2: 243,36 ms.
- Seed 3: 8.732,21 ms.

Latensi berbeda cukup jauh sehingga perlu pengukuran ulang sebelum implementasi produksi.

## Alasan pemilihan
MobileNetV3 Large memiliki MAE validasi yang baik dan ukuran artefak lebih kecil dibandingkan EfficientNet-B0 dan ResNet18. Model ini menjadi kandidat berdasarkan keseimbangan akurasi dan ukuran, dengan catatan latensi belum stabil.

## Keterbatasan
Hasil di atas merupakan eksperimen anggota 123450103, bukan eksperimen mandiri anggota 123450068. Prediksi validasi dan label berpasangan belum dicantumkan karena belum diverifikasi. Skrip inferensi mandiri dan pengukuran latensi ulang masih perlu dilengkapi.
EOF              

