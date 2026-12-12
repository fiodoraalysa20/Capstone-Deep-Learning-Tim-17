# Protokol evaluasi tim — Tim 17 (Taksiran Kecepatan Kipas dari Video)

Diisi Penjaga Data & Evaluasi pada Sprint 0, digabung ke `main` lewat *pull request* yang
disetujui pembimbing, lalu **dibekukan**. Perubahan setelah itu hanya lewat *pull request*
baru yang disetujui pembimbing.

| Butir | Isi |
|---|---|
| Kasus (dari kartu Kasus tim) | Taksiran kecepatan kipas (`% duty`) dari video urutan 10 frame (10 fps) |
| Sumber dataset | Sesi meja eksperimen & simulasi (`data/`, spesifikasi `t17-kecepatan-kipas-video.yaml`) |
| Jenis tugas (`TUGAS`) | `regresi` |
| Target / label | Persentase *duty cycle* kipas (`0.0%` – `100.0%`, dari nilai PWM `0` – `255` pada `aktuator.csv`) |
| Ukuran data latih / validasi / uji | Dibagi per satuan ulangan kondisi (`70%` latih / `15%` validasi / `15%` uji) |
| Cara split | Pemisahan berbasis kelompok ulangan (*group split* deterministik `SEED_SPLIT = 2026`); tidak ada ulangan yang muncul di latih dan uji sekaligus |
| Metrik utama untuk komparasi | `MAE (% duty)` (didampingi `RMSE` dan `R2`) |
| Praproses yang sama untuk semua model | 1) Citra `kamera/` `640×480` (10 fps) dipotong (*crop*) pada Region of Interest (ROI) daerah kipas dan diubah ke skala keabuan `64×64`; 2) Buang `1 detik pertama` (`10 frame` awal) setiap kondisi untuk menghilangkan transien inersia; 3) Susun urutan `10 frame` (1 detik) menjadi satu sampel masukan `(10, 64, 64)`; 4) Normalisasi Z-score `(x - mean) / std` dihitung **hanya dari data latih** |
| Anggaran komputasi per run | ≤ 20 menit CPU laptop |
| Evaluasi data uji | Sekali, oleh Penjaga Data, pada sprint terakhir (`--pred-test`) |
| `data_hash` acuan Sprint 2 | `ac4b9ac3fc7d10f3063967af0dcc35b4` |

Disetujui pembimbing pada: *(tautan pull request ke `main`)*

## Protokol Sprint 2 — DoD A

Sprint 2 menggunakan berkas Sprint 1 yang sama; tidak ada akuisisi atau pengambilan ulang
data. Acuan yang harus dipenuhi adalah protokol Sprint 1: klip dari detik 2–5, split per
ulangan, dan normalisasi dari data latih saja. Implementasi saat ini **belum selaras**:
loader yang ada membuang 1 detik dan mengelompokkan per baris kondisi. Karena itu hasil TL
Sprint 2 yang sudah tersimpan berstatus WIP dan belum dapat diklaim memenuhi DoD A; loader
perlu diselaraskan dan eksperimen terkait dijalankan ulang sebelum hasil final.

- Sasaran protokol: masukan klip 1 detik pada 10 fps, ROI/crop dan normalisasi yang
  ditetapkan Sprint 1, serta pemisahan deterministik berbasis ulangan.
- Data validasi dipakai untuk ablation dan pemilihan konfigurasi. Data uji tidak dievaluasi
  pada Sprint 2; jangan jalankan `--final`.

Perubahan Sprint 2 hanya menambah rancangan dan pelaporan eksperimen:

1. Minimal dua ablation dicatat; setiap ablation memakai satu seed.
2. S0 (semua klip validasi) dan S1 (tanpa klip duty 0 dengan flag putaran sisa) dilaporkan
   berdampingan; S0 tidak boleh disembunyikan.
3. Konfigurasi terpilih dijalankan dengan seed 1, 2, dan 3. Laporkan rerata dan simpangan
   baku. Jika membandingkan TL dan CNN, sertakan MAE, latensi, serta ukuran ONNX.
4. Flag putaran sisa dipertahankan dari kunci/metadata eksperimen; bila flag tidak tersedia,
   keterbatasan dan aturan operasional yang dipakai harus dinyatakan di laporan.

Hash acuan yang diberikan untuk penyelarasan anggota tim adalah
`ac4b9ac3fc7d10f3063967af0dcc35b4`. Jika hash yang dihitung dari berkas lokal berbeda,
hasil tersebut tidak boleh dilabeli cocok dengan acuan; selisih harus direkonsiliasi sebelum
PR dinyatakan memenuhi DoD.
