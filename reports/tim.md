# Laporan Tim — Sprint 2 (draf kerja, belum final)

> Draf ini disusun dari artefak yang saat ini ada di `results/`. Angka dicatat sebagai fakta
> beserta sumber dan status hash-nya; hasil dengan hash berbeda **tidak** dipakai untuk
> klaim perbandingan lintas-model. Jangan gunakan sebagai laporan final sebelum daftar
> blocker di bagian akhir diselesaikan.

> **Status:** laporan dan Task 1–3 masih WIP. Hash berkas mentah TL sudah cocok dengan
> acuan setelah MANIFEST diselaraskan, tetapi loader TL belum mengikuti jendela detik 2–5
> dan split per ulangan. Angka TL karenanya provisional; bukti Papan Tim dan isian anggota
> lain juga belum tersedia.

## Ringkasan

Kasus: menaksir duty PWM kipas (%) dari klip video 10 frame pada 10 fps. Status tim L1:
data Sprint 1 dianggap cukup untuk menjawab pertanyaan kasus dan protokol tidak boleh
berubah diam-diam. Sprint 2 tidak mengambil data baru dan tidak menjalankan evaluasi uji.

**Temuan sementara:** artefak TL mencatat MAE validasi S0 `8.7625 ± 0.1308` (3 seed),
sedangkan GRU mencatat `9.7039 ± 0.6061` (3 seed). Angka TL provisional karena loader
belum sesuai protokol beku. Ini belum menjadi pemilihan model tim: hash/protokol hasil
anggota lain belum seluruhnya selaras, dan latensi TL seed 3 perlu diverifikasi.

Catatan pembimbing `TL MAE 12.4%` dan penebak rata-rata `27.9%` dipertahankan sebagai
konteks Sprint 1, bukan digabungkan dengan angka lokal Sprint 2 yang belum terrekonsiliasi.

## Protokol

- Kontrak Sprint 1 yang harus dipertahankan: klip 1 detik pada 10 fps, jendela detik 2–5,
  split per ulangan dengan seed 2026, normalisasi dari data latih saja.
- Metrik utama: MAE % duty; tampilkan S0 (semua klip validasi), S1 (tanpa putaran sisa),
  dan MAE per taraf. Jangan menghapus klip putaran sisa diam-diam.
- Data uji belum dievaluasi: artefak Sprint 2 yang diperiksa menunjukkan `n_test=0`.
  Jangan menjalankan `--final`.
- Jumlah data yang dimuat implementasi saat ini: 981 latih, 208 validasi, 201 uji. Jumlah
  ini berbeda dari sebagian catatan Sprint 1 (633/216/214); kesesuaian implementasi dengan
  unit split “ulangan” dan jendela detik 2–5 harus dikonfirmasi sebelum menyatakan protokol
  beku telah dipenuhi.
- Hash target tim: `ac4b9ac3fc7d10f3063967af0dcc35b4`. Hash yang tercatat pada artefak lokal
  TL (`results/123450103/metrics.json`) sekarang `ac4b9ac3fc7d10f3063967af0dcc35b4`
  setelah daftar path MANIFEST diselaraskan dengan arsip Sprint 1. Artefak anggota lain
  masih mencatat `baec64797a59464e66d488b7b73d5b8f`, `41cb0c1ba3b725dd81e0e214326f50b1`,
  atau `eb790c5fb3d49a3537b2b9220ba8dbc8`. Hash berkas mentah yang cocok tidak membuktikan
  praproses/split sama; komparasi lintas-model belum sah.

## Hasil yang tersedia

MAE diringkas sebagai rerata ± simpangan baku sampel antar-seed. “Hash di artefak” merujuk
ke `metrics.json` terbaru atau arsip run; bila ringkasan tidak membawa hash, hal itu
ditandai.

| Jalur / artefak | Seed tersedia | MAE S0 validasi (%) | MAE S1 (%) | Parameter / fitur | Latensi inferensi | Hash / status |
|---|---:|---:|---:|---:|---:|---|
| Penebak rata-rata latih (`sprint2_nondl_summary.json`) | 1 split | 27.4447 | 23.9891 | 0 parameter | tidak berlaku | hash tidak ada di ringkasan |
| Baseline non-DL N1 (`sprint2_nondl_summary.json`) | 1–3 | 14.8895 ± 0.2263 | 15.0131 ± 0.2441 | 16 fitur; parameter belum dicatat | belum dicatat | ringkasan tanpa hash; `metrics.json` seed 1: `41cb…` |
| CNN 123450051 (`sprint2_summary.json`) | 1–3 | 21.3747 ± 7.9826 | 22.0501 ± 8.4055 | belum dicatat | belum dicatat | ringkasan tanpa hash; `metrics.json` seed 1: `41cb…` |
| TL 123450103, MobileNetV3-Large | 1–3 | 8.7625 ± 0.1308 | 8.5131 ± 0.0732 | 3,407,153 | seed 2: 243.36 ms; seed 3: 8732.21 ms* | `metrics.json`: `ac4b…`; protokol belum sesuai |
| RNN 123450106, GRU diff h=64 | 1–3 | 9.7039 ± 0.6061 | 9.6090 ± 0.6765 | 52,897 | 8.32 ± 1.53 ms | ketiga arsip run: `baec…`, n_val=208 |
| AE 123450068 | 1 | 78.2134 | — | belum dicatat | belum dicatat | `eb790…`, n_val=25; bukan hasil Sprint 2 yang sebanding |

`*` Latensi TL seed 3 adalah angka yang tercatat di `ringkasan_tl.json`; nilainya jauh
berbeda dari seed 2 dan perlu pengukuran ulang dengan kondisi yang konsisten sebelum
dipakai untuk memilih B-min.

### Ablation yang sudah ada

| Jalur | Ablation | Hasil validasi yang tercatat | Kesimpulan sementara |
|---|---|---|---|
| CNN 123450051 | T0 regresi vs T1 klasifikasi, seed 1 | T0 MAE 17.9293; T1 MAE 15.7089, akurasi 0.3221, F1-macro 0.2515. Dari 21 label 224, 21 diprediksi 255; 17/20 label 255 diprediksi benar. | Klasifikasi memperbaiki MAE seed 1, tetapi kebingungan 224→255 nyata; cek hasil multi-seed dan hash. |
| CNN 123450051 | S0 vs S1 | S0 MAE 17.9293 (208 klip); S1 18.4338 (200 klip; 8 klip sisa dikeluarkan). | S1 menaikkan MAE 0.5045 poin pada seed 1; laporkan keduanya. |
| RNN 123450106 | T0 regresi vs T1 klasifikasi, seed 1 | T0 MAE 9.1583; T1 MAE 9.7002, akurasi 0.5048, F1-macro 0.4461. Dari 21 label 224, 20 diprediksi 255; 19/20 label 255 benar. | Regresi memiliki MAE lebih rendah; kebingungan taraf tinggi tetap terlihat. |
| Non-DL | N0 energi vs N1 energi + fitur tambahan, seed 1 | N0 MAE 23.0959; N1 MAE 14.6677. | Fitur tambahan menurunkan MAE 8.4281 poin pada seed 1; samakan hash sebelum komparasi lintas-jalur. |
| TL 123450103 | S0 vs S1, 3 seed | S0 MAE 8.7625 ± 0.1308; S1 8.5131 ± 0.0732. S1 mengecualikan 26/208 klip per seed. | S1 menurunkan MAE rerata 0.2495 poin; S0 tetap dilaporkan. Dihitung dari prediksi validasi tersimpan, tanpa melatih ulang. |
| TL 123450103 | T0 regresi vs T1 klasifikasi, seed 1 | T0 MAE 8.6229; T1 MAE 10.3337, akurasi 0.4375, F1-macro 0.4298. Dari 21 label 224, 14 diprediksi 255; dari 20 label 255, 4 diprediksi 224. | T0 memiliki MAE lebih rendah; kebingungan 224↔255 masih terjadi. |

## Analisis

**Fakta:** hasil klasifikasi CNN dan RNN menunjukkan salah klasifikasi 224 ke 255 pada sebagian
besar klip duty 224. **Interpretasi:** temuan ini konsisten dengan catatan pembimbing bahwa
bilah kabur pada 10 fps menyulitkan pembedaan 224 dan 255. **Batas:** metrik lintas-model
belum dapat ditafsirkan sebagai perlombaan yang adil karena hash pada artefak tidak seragam.

Pengaruh mengeluarkan klip putaran sisa tidak searah pada semua jalur seed 1: MAE TL turun
0.1608 poin, sedangkan CNN naik 0.5045 poin dan N1 naik 0.1655 poin. Karena itu S0 dan S1
harus tetap dilaporkan, bukan memilih salah satunya tanpa aturan protokol yang eksplisit.

## Rekomendasi

**Belum menetapkan B-min.** TL dan RNN memiliki tiga seed pada hash `baec…`; MAE TL lebih
rendah pada artefak tersebut, tetapi hasil CNN 3-seed belum terbukti memakai hash yang sama.
Ukuran artefak ONNX TL yang tersedia sekitar 13.37 MB, namun latensi seed 3 perlu diverifikasi.
Pilih prototipe setelah hash, MAE S1, latensi, dan ukuran model dapat dibandingkan pada
protokol yang sama.

## Pembagian kerja dan tindak lanjut

| NIM | Jalur / tanggung jawab | Status artefak | Perlu tindak lanjut |
|---|---|---|---|
| 123450051 | CNN | Ringkasan ablation dan 3 seed tersedia | Pemilik konfirmasi hash per seed, parameter/latensi, serta bagian laporan. |
| 123450068 | AE | Artefak yang ada hanya seed 1, n_val=25, hash `eb790…` | Pemilik kirim hasil Sprint 2 yang sebanding atau nyatakan batas/ketidaktersediaan data. |
| 123450103 | TL | Tiga seed lokal; S0/S1 tiga seed; T0/T1 seed 1 | Verifikasi hash dan latensi ONNX; tinjau baris AI_LOG sendiri. |
| 123450106 | RNN | Tiga seed dan ablation tersedia pada hash `baec…` | Pemilik konfirmasi protokol/angka final dan lengkapi bagian laporannya. |

Semua anggota tetap perlu mengisi Log Sprint dan satu baris AI_LOG masing-masing. Sprint Goal,
standup, dan Log Sprint berada di Papan Tim dan perlu diperbarui/dikonfirmasi oleh anggota
yang memiliki akses. Draf ini belum menggantikan pekerjaan tersebut.

## Blocker sebelum finalisasi

1. Rekonsiliasi hash lokal terhadap target tim `ac4b9ac3fc7d10f3063967af0dcc35b4`; jangan
   mengisi hash target secara manual.
2. Pastikan split betul-betul per ulangan dan jendela sesuai detik 2–5; selesaikan selisih
   jumlah sampel yang tercatat di dokumen Sprint 1.
3. Lengkapi ablation dan metrik yang belum ada per jalur, lalu bangun ulang tabel agregat dari
   arsip hasil yang hash-nya dapat dipertanggungjawabkan.
4. Minta tiap anggota mengisi Log Sprint, bagian laporan, dan baris AI_LOG-nya sendiri.
5. Catat Sprint Goal dan bukti DoD A/B-min di Papan Tim. Tidak ada evaluasi `--final` pada
   Sprint 2.
