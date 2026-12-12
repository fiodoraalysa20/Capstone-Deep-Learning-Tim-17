# AI_LOG — Capstone Tim 17

Satu baris per pemakaian AI yang bermakna (ChatGPT, Claude, Copilot, Gemini, dan sejenisnya).
Ringkas dan jujur; transkrip penuh tidak diminta. Yang dinilai bukan "pakai AI atau tidak",
melainkan "mengerti atau tidak" — isi kolom terakhir dengan apa yang Anda ubah dari keluarannya.

| Tanggal | Siapa (NIM) | Alat | Untuk apa | Apa yang diubah dari keluarannya |
|---|---|---|---|---|

| 2026-11-29 | Ginda Fajar Riadi Marpaung (123450103) | Gemini | Diskusi akar masalah prediksi kolaps pada `avg-pool` (model menjadi *permutation-invariant* terhadap urutan 10 frame) dan opsi perbaikan `TemporalConv1D` | Memilih desain `TemporalConv1D` 2 lapis (`kernel=3, padding=1`) + BN + ReLU dengan `temporal_dim=128` dan memverifikasi sendiri perubahannya pada `models/123450103/model.py` serta uji ulang 3 backbone |
| 2026-11-29 | Ginda Fajar Riadi Marpaung (123450103) | Gemini | Memahami alur kode `models/123450103/run.py` (*feature caching* pada mode `frozen`, pengaturan `BatchNorm2d` pada mode `partial`, dan ekspor ONNX) | Menyesuaikan parameter eksperimen (hyperparameter search, 2 ablation, dan 3 seed) agar sesuai anggaran waktu CPU ≤20 menit/run dan protokol tim |
| 2026-11-29 | Ginda Fajar Riadi Marpaung (123450103) | Gemini | Audit kelengkapan hasil run 3-seed, penyusunan `models/123450103/catatan.md`, dan draf `reports/individu/123450103.md` | Memeriksa dan mencocokkan kembali seluruh angka metrik (`val_mae`, `val_rmse`, `val_r2`), durasi, serta ukuran ONNX terhadap file JSON di `results/123450103/runs/` |
| 2026-11-11 | 123450051 | Gemini | draf catatan sesi dan kerangka awal model CNN| menyesuaikan isi catatan dengan data asli di laptop, menambah pembacaan data simulasi di `data.py`, serta merapikan ukuran input dan opsi *run* model |
| 2026-12-12 | 123450103 | Copilot SDK di VS Code | Validasi hash MANIFEST, tinjau ablation TL, dan rapikan laporan Sprint 2 | Mengoreksi daftar path agar hash mentah cocok dengan `ac4b9ac3fc7d10f3063967af0dcc35b4`; menandai hasil TL provisional; tidak mengubah nilai MAE/RMSE/F1 atau mengevaluasi data uji |

| Belum dikonfirmasi | 123450068 | Claude dan ChatGPT (dilaporkan rekan; perlu konfirmasi) | Tujuan penggunaan belum dikonfirmasi pemilik jalur AE | Perubahan keluaran belum dikonfirmasi; jangan dianggap sebagai pernyataan anggota |
| Belum dikonfirmasi | 123450106 | AI digunakan (alat belum disebut; dilaporkan rekan) | Tujuan penggunaan belum dikonfirmasi pemilik jalur RNN | Perubahan keluaran belum dikonfirmasi; jangan dianggap sebagai pernyataan anggota |
