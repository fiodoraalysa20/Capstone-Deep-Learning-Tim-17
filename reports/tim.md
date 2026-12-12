# Laporan Tim 17 — Sprint 2 (berdasarkan artefak yang tersedia)

> **Status: draf, belum memenuhi DoD penuh.** Angka di bawah diambil dari berkas `results/`
> yang ada. Hasil dengan hash/protokol berbeda tidak dianggap sebagai perbandingan adil.
> Nilai yang tidak tercatat ditulis **belum diukur**; tidak diganti dengan angka perkiraan
> karena perkiraan bukan bukti eksperimen.

## Ringkasan

Kasus: taksiran duty PWM kipas (%) dari klip video 1 detik, 10 fps. Data Sprint 1 dipakai
apa adanya; tidak ada akuisisi ulang dan tidak ada evaluasi `--final`.

**Temuan sementara:** pada hasil lokal, TL MobileNetV3-Large mencatat MAE validasi S0
`8.7625 +/- 0.1308` dan S1 `8.5131 +/- 0.0732` dari tiga seed. Hasil ini **provisional**:
loader yang menjalankannya belum mengikuti seluruh protokol Sprint 1. Karena itu angka TL
belum dapat dipakai untuk memilih model tim atau menetapkan B-min.

Catatan pembimbing Sprint 1 (`TL MAE 12.4%` vs penebak rata-rata `27.9%`) adalah konteks
Sprint 1, bukan hasil Sprint 2 dan tidak digabung dengan tabel di bawah.

## Protokol dan integritas data

- Acuan yang harus dipertahankan: klip dari detik 2–5, split per ulangan, normalisasi dari
  data latih saja. Tidak ada perubahan data atau penggunaan data uji Sprint 2.
- MANIFEST kanonis berkas mentah lokal menghasilkan hash target
  `ac4b9ac3fc7d10f3063967af0dcc35b4`. Hash ini menandai berkas mentah, bukan kesamaan
  pemrosesan, split, atau validasi antarjalur.
- **Penyimpangan implementasi:** loader saat ini membuang 1 detik awal dan mengelompokkan
  per baris kondisi, sedangkan acuan memerlukan jendela detik 2–5 dan split per ulangan.
  Loader menghasilkan 981 latih / 208 validasi / 201 uji, berbeda dari catatan Sprint 1
  633 / 216 / 214. Penyebab selisih jumlah belum diselesaikan.
- Artefak metrik yang diperiksa menunjukkan `n_test=0`; data uji belum dievaluasi.
- Tiga tes protokol lulus, tetapi tes split memakai grup sintetis; belum membuktikan bahwa
  satuan ulangan nyata tidak bocor antarbagian pada data tim.

## Hasil validasi yang tersedia

MAE ditulis sebagai rerata +/- simpangan baku sampel jika tiga seed tersedia. S0 berarti
semua klip validasi; S1 mengecualikan klip yang ditandai putaran sisa. Karena hash dan/atau
protokol antarjalur tidak seragam, tabel ini inventaris hasil, **bukan perlombaan model**.

| Jalur / model | Seed | MAE S0 (% duty) | MAE S1 (% duty) | Parameter / fitur | Latensi / ukuran | Hash artefak dan catatan |
|---|---:|---:|---:|---|---|---|
| Penebak rerata latih | 1 split | 27.4447 | 23.9891 | 0 parameter | Tidak berlaku | Ringkasan non-DL; hash ringkasan tidak tercatat |
| Non-DL N0, energi saja | 1 ablation | 23.0959 | 23.5153 | 5 fitur | 0.376 s run; inferensi belum diukur | Ringkasan ablation; hash tidak tercatat |
| Non-DL N1, energi + fitur temporal/tekstur | 1–3 | 14.8895 +/- 0.2263 | 15.0131 +/- 0.2441 | 16 fitur | 2.125 s run seed 1; inferensi belum diukur | Seed 1 `41cb...`; ringkasan seed 2–3 tanpa hash |
| CNN 3D v2 | 1–3 | 21.3747 +/- 7.9826 | 22.0501 +/- 8.4055 | Belum dicatat | Run rata-rata 401.1 s; latensi/ukuran belum diukur | Seed 1 `41cb...`; ringkasan seed 2–3 tanpa hash |
| TL MobileNetV3-Large | 1–3 | 8.7625 +/- 0.1308 | 8.5131 +/- 0.0732 | 3,407,153 | ONNX sekitar 13.37 MB; latensi tidak konsisten: seed 2 243.36 ms, seed 3 8732.21 ms | `metrics.json` `ac4b...`; hasil tetap provisional karena protokol |
| RNN CNN+GRU diff h=64 | 1–3 | 9.7039 +/- 0.6061 | 9.6090 +/- 0.6765 | 52,897 | 8.32 +/- 1.53 ms; ukuran ONNX belum dicatat | Run `baec...`; protokol/hash berbeda dari target |
| Autoencoder | 1 | 78.2134 | Belum tersedia | Belum dicatat | Run 17 s; latensi/ukuran belum diukur | `eb790...`, `n_val=25`; bukan hasil yang sebanding |

Durasi run adalah waktu pelatihan/eksekusi yang tercatat, bukan latensi inferensi. Estimasi
latensi atau parameter tidak disajikan sebagai hasil karena belum diukur dari artefak yang
sebanding.

## Ablation

| Jalur | Variasi dan hasil | Kesimpulan yang didukung artefak |
|---|---|---|
| CNN, seed 1 | T0 regresi MAE 17.9293; T1 klasifikasi MAE 15.7089, akurasi 0.3221, F1-macro 0.2515. S0 17.9293; S1 18.4338. | T1 memberi MAE lebih rendah pada seed ini, tetapi akurasi/F1 rendah dan seluruh 21 sampel duty 224 diprediksi 255. Bukan bukti pemenang umum. |
| Non-DL, seed 1 | N0 energi saja S0/S1 23.0959/23.5153; N1 fitur tambahan 14.6677/14.8332. | N1 menurunkan MAE S0 8.4281 poin pada seed 1; dukungan fitur tambahan bersifat lokal pada split ini. |
| TL, seed 1 | T0 regresi MAE 8.6229; T1 klasifikasi 9 taraf MAE 10.3337, akurasi 0.4375, F1-macro 0.4298. S0/S1 untuk konfigurasi regresi tiga seed 8.7625/8.5131. | T0 lebih baik pada seed 1; kebingungan 224/255 terlihat. Semua angka masih provisional karena loader. |
| RNN, seed 1 | T0 regresi MAE 9.1583; T1 klasifikasi MAE 9.7002, akurasi 0.5048, F1-macro 0.4461. S0/S1 tiga seed 9.7039/9.6090. | T0 lebih baik pada seed 1; 20 dari 21 label 224 diprediksi 255. |
| AE | Catatan menyebut variasi dimensi laten dan aktivasi decoder, tetapi hasil ablation Sprint 2 tidak tersedia. | Jangan mengklaim ablation AE selesai tanpa artefak hasilnya. |

### Putaran sisa dan kebingungan taraf

- CNN: S1 mengeluarkan 8 klip; MAE khusus putaran sisa belum tercatat.
- N0/N1 dan penebak: masing-masing 26 klip; MAE klip sisa berturut-turut 40.5241,
  26.8723, dan 51.6344.
- RNN: 26 klip per seed; MAE putaran sisa seed 1–3: 9.8718, 10.9264, 10.3061.
- TL: 26 klip dikeluarkan per seed; MAE khusus putaran sisa belum tercatat.
- AE: jumlah dan MAE putaran sisa belum tersedia.
- Kebingungan 224/255 pada klasifikasi: CNN salah memetakan 21/21 label 224 ke 255;
  RNN 20/21; TL 14/21. Pada kelas 255, CNN benar 17/20, RNN 19/20, TL mencatat
  4/20 label 255 diprediksi sebagai 224. Ini konsisten dengan dugaan aliasing/bilah kabur,
  tetapi hasil lintas-jalur tidak sebanding sebelum protokol disamakan.

## Analisis dan rekomendasi

**Fakta:** MAE TL terendah di antara angka lokal yang tersedia, tetapi data/hash/protokol
antarjalur tidak sepenuhnya sama. Latensi TL seed 3 jauh berbeda dari seed 2. CNN sangat
bervariasi antar-seed; AE hanya memiliki satu hasil dengan 25 sampel validasi.

**Interpretasi:** gerak bilah yang tersampling pada 10 fps dapat membuat duty tinggi
`224` dan `255` tampak serupa. Pada duty 0 setelah duty tinggi, label perintah belum tentu
mewakili putaran aktual karena inersia motor.

**Dugaan:** memperbaiki representasi temporal mungkin membantu, tetapi belum diuji ulang
dengan split dan jendela resmi yang sama.

**Rekomendasi B-min: belum ditetapkan.** Jangan memilih TL hanya dari MAE saat ini.
Bandingkan ulang TL dan CNN pada protokol/hash yang sama; ukur latensi dan ukuran ONNX
masing-masing. Jika angka tetap berbeda besar, laporkan batasnya dan alasan keputusan.

## Pembagian kerja berdasarkan artefak repo

| NIM | Jalur | Artefak yang ditemukan | Konfirmasi / bagian laporan |
|---|---|---|---|
| 123450051 | CNN | Catatan model, ablation T0/T1 dan S0/S1, ringkasan tiga seed | Pemilik perlu mengonfirmasi protokol, hash, latensi/ukuran, dan tinjau bagian CNN |
| 123450068 | AE | Catatan model; satu `metrics.json`, `n_val=25` | Hasil Sprint 2/ablation tiga seed belum tersedia; pemilik perlu mengisi atau menyatakan keterbatasan |
| 123450103 | TL | Catatan model, T0/T1, S0/S1 tiga seed, prediksi validasi | Angka provisional; perlu loader sesuai protokol dan tinjau bagian TL |
| 123450106 | RNN | Tiga run, ablation T0/T1, ringkasan S0/S1 | Pemilik perlu mengonfirmasi hash/protokol dan tinjau bagian RNN |

## Log tim, AI, dan status DoD

- **Papan Tim:** Sprint Goal, standup, Log Sprint setiap anggota, serta bukti DoD A/B-min
  perlu diperbarui/dikonfirmasi di Papan Tim; kontennya tidak tersedia di repo ini.
- **AI_LOG:** catatan NIM 123450051 dan 123450103 tersedia. Baris NIM 123450068 dan
  123450106 hanya placeholder berdasarkan laporan rekan, belum konfirmasi pemilik; tanggal,
  tujuan, dan perubahan keluaran harus diverifikasi anggota masing-masing.
- **Task 1:** ablation dan tiga seed tercatat, tetapi hasil belum memenuhi DoD karena mismatch
  protokol belum diperbaiki dan run belum diulang.
- **Task 2:** hash berkas mentah dan tiga tes terverifikasi; protokol loader dan bukti split
  unit ulangan nyata belum terpenuhi.
- **Task 3:** laporan ini merangkum bukti yang ada; belum final sampai pemilik jalur dan
  Papan Tim melengkapi konfirmasi di atas.
- Tidak ada data uji Sprint 2 yang dievaluasi.
