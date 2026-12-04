# Sprint Goal Sprint 1 — Tim 17 (Taksiran Kecepatan Kipas dari Video)

> Data sesi primer meja (`sesi-20261120-095538`, 360 kondisi, 19.810 bingkai kamera 10 fps) masuk dan terverifikasi lewat `data/MANIFEST.json`, protokol evaluasi (`src/protokol/data.py` & `src/protokol/PROTOKOL.md`) dibekukan dengan pemisahan per ulangan (`SEED_SPLIT = 2026`), mutu data diperiksa, dan keempat jalur DL (`CNN`, `TL`, `RNN`, `AE`) beserta pembanding non-DL menghasilkan `metrics.json` valid minimal 1 seed pada data primer meja untuk Demo Sprint 1.

- [x] Berkas rencana final `t17-kecepatan-kipas-video.yaml` disetujui pembimbing dan sesi primer 360/360 kondisi (`sesi-20261120-095538`, kamera 10 fps) terekam beserta `MANIFEST.json`.
- [x] `src/protokol/data.py`, `src/protokol/PROTOKOL.md`, pemotongan ROI kipas 10 frame (buang 1 detik awal transien), dan group split per ulangan (`SEED_SPLIT = 2026`) dibekukan di `main`.
- [x] Pemeriksaan mutu data didokumentasikan (`sprint/sprint-1/reports/mutu-data.md`): arus mengikuti duty (`0–246,8 mA`), kabur gerak pada duty tinggi (`224` vs `255`), dan 95 klip duty `0` berputar sisa.
- [ ] Keempat jalur (`CNN` `123450051`, `TL` `123450103`, `RNN` `123450106`, `AE` `123450068`) serta pembanding non-DL memiliki `results/<nim>/metrics.json` valid minimal 1 seed pada data primer meja di `main` *(saat ini `123450051` sudah di `main`; `123450103` sudah ada hasil primer di branch `123450103/tl-3seed`; `123450068` di branch `kirim-123450068`; `123450106` masih menunggu eksekusi pada data primer)*.
- [ ] Log Sprint 1 seluruh anggota terisi di Papan Tim Workbench dan Demo Sprint 1 (`DEMO.md`, `reports/deck_demo_sprint1_tim17.pptx`, `reports/naskah_demo_sprint1_tim17.docx`) diunggah.
