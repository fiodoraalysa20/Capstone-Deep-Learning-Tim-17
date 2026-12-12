# AI_LOG — Capstone Tim 17

Satu baris per pemakaian AI yang bermakna. Setiap anggota mengisi dan meninjau barisnya
sendiri; ringkasan perlu jujur menyebutkan apa yang diperiksa atau diubah dari keluaran AI.

| Tanggal | Siapa (NIM) | Alat | Untuk apa | Apa yang diubah dari keluarannya |
|---|---|---|---|---|
| 2026-11-11 | 123450051 | Gemini | Draf catatan sesi dan kerangka awal model CNN | Menyesuaikan isi catatan dengan data asli di laptop, menambah pembacaan data simulasi di `data.py`, serta merapikan ukuran input dan opsi run model. |
| 2026-11-29 | Ginda Fajar Riadi Marpaung (123450103) | Gemini | Diskusi akar masalah prediksi kolaps pada `avg-pool` dan opsi perbaikan `TemporalConv1D` | Memilih desain `TemporalConv1D` 2 lapis (`kernel=3, padding=1`) + BN + ReLU dengan `temporal_dim=128`, lalu memverifikasi sendiri hasil eksperimen pada tiga backbone. |
| 2026-11-29 | Ginda Fajar Riadi Marpaung (123450103) | Gemini | Memahami alur `models/123450103/run.py`, feature caching, BatchNorm, dan ekspor ONNX | Menyesuaikan parameter eksperimen agar sesuai anggaran CPU dan mencocokkan ulang angka dengan arsip JSON. |
| 2026-11-29 | Ginda Fajar Riadi Marpaung (123450103) | Gemini | Audit 3-seed, catatan model, dan draf laporan individu | Memeriksa metrik, durasi, dan ukuran ONNX terhadap file di `results/123450103/runs/`. |
| 2026-12-12 | Ginda Fajar Riadi Marpaung (123450103) | Copilot SDK di VS Code | Validasi DoD Sprint 2 TL, ablation satu-seed T0/T1, ringkasan S0/S1, dan draf laporan tim | Memeriksa hasil terhadap artefak JSON/prediksi; menghitung S0/S1 tanpa melatih ulang; menandai hash yang tidak cocok sebagai blocker, dan tidak mengubah hash secara manual atau mengevaluasi data uji. |

Anggota lain perlu menambahkan baris penggunaan AI atau pernyataan tidak menggunakan AI,
serta mengisi sendiri kolom terakhir sebelum laporan tim dinyatakan final.
