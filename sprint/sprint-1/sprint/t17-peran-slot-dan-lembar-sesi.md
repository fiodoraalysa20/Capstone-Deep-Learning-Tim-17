# Tim 17: Pembagian Peran Slot dan Lembar Sesi

**Judul:** Taksiran kecepatan kipas dari video · **Pilar:** Citra · **Pembimbing:** Ade Lailani · **Pengelola meja:** Ardika Satria, S.Si.,M.Si.
**Slot operator:** Jumat, 13 Nov 2026, 10.00–10.30 · **Slot otomatis:** Sesi penuh 33 menit(`tim00/sesi-20261128-200001`) · **Uji purwarupa:** Selasa, 8 Des 2026, 10.30–11.00

---

# Bagian A. Pembagian Peran Slot

Tim beranggotakan 4 orang, sehingga **pencatat kejadian dan penjaga bingkai dirangkap satu orang** (sesuai panduan metode bagian 4). Rencana tim 17 sepenuhnya otomatis dan tanpa partisipan manusia, jadi peran koordinator partisipan difokuskan pada koordinasi dengan pengelola meja dan pembimbing. Audio tidak direkam, sehingga peran "penjaga suara" tidak berlaku; yang dijaga hanya **bingkai kamera**.

## A.1 Tabel peran

| No | Peran | Pemegang | Jalur model | Tugas selama slot |
|---|---|---|---|---|
| 1 | Operator perekam | Fiodora Alysa Juandi (`123450051`) | CNN | Menjalankan `meja.py`, menjalankan uji satu-dua kondisi lalu sesi percobaan, menghentikan dengan Ctrl+C bila ada masalah, memastikan baris log "Selesai" dan `manifest.json` muncul |
| 2 | Operator alat | Ginda Fajar Riadi Marpaung (`123450103`) | TL | Mencocokkan posisi benda dengan foto acuan meja, memastikan tiang kamera tidak bergeser, membersihkan bingkai dari benda di luar rencana, mengembalikan meja ke keadaan acuan setelah slot |
| 3 | Koordinator (pengganti koordinator partisipan) | Haikal Fransisko Simbolon (`123450106`) | RNN | Datang lebih awal, menyerahkan berkas `t17-….yaml` final ke pengelola, menyepakati keadaan lampu ruang selama slot otomatis, menghubungi pembimbing dan pengelola, mengurus penyalinan data ke flash disk tim |
| 4 | Pencatat kejadian + penjaga bingkai | Mia al Musdari (`123450068`) | AE | Mengisi lembar sesi (nomor kondisi terganggu, waktu, keterangan); mengawasi pratinjau kamera dan memberi tanda bila ada orang lewat, bayangan, atau bingkai bergeser |

> Peran di atas adalah **peran slot**, terpisah dari jalur model. Kolom jalur model hanya pengingat satu jalur per anggota; boleh disesuaikan.

## A.2 Pengganti (cadangan)

Bila ada anggota berhalangan, peran diambil alih sebagai berikut (isi sebelum slot):

| Peran | Pengganti |
|---|---|
| Operator perekam | Ginda Fajar Riadi Marpaung (`123450103`) |
| Operator alat | Fiodora Alysa Juandi (`123450051`) |
| Koordinator | Mia al Musdari (`123450068`) |
| Pencatat + penjaga bingkai | Haikal Fransisko Simbolon (`123450106`) |

## A.3 Tugas per tahap

| Tahap | Operator perekam | Operator alat | Koordinator | Pencatat + penjaga bingkai |
|---|---|---|---|---|
| **Sebelum slot** | Menjalankan simulasi (360 kondisi, ±33 menit); menyiapkan pembanding non-DL pada simulasi | Menyiapkan daftar benda yang harus disingkirkan dari bingkai | Memastikan rencana final disetujui dan diserahkan sebelum slot 13 Nov 10.00; menyepakati keadaan lampu ruang | Mencetak lembar sesi; menyiapkan pemotong jendela dan `PROTOKOL.md` pada data simulasi |
| **Tiba** (10 menit awal) | Menyiapkan laptop dan repo | Membandingkan meja dengan foto acuan | Menyerahkan berkas YAML ke pengelola | Mengisi header lembar sesi |
| **Pemeriksaan perangkat** | Mendampingi `meja.py periksa` | Memeriksa bingkai kamera dan posisi tiang | Mencatat keadaan lampu ruang | Mencatat hasil pemeriksaan |
| **Uji satu kondisi** | Menjalankan dan menghentikan dengan Ctrl+C | Memeriksa citra kipas | Mengonfirmasi dengan pembimbing | Memberi catatan "uji" di lembar sesi |
| **Sesi percobaan** (±10 menit) | Menjalankan rencana asli | Mengawasi kipas dan lampu | Mendampingi pembimbing memeriksa citra | Mencatat gangguan dengan nomor kondisi `[n/360]` |
| **Setelah slot** | Menunggu `manifest.json` | Mengembalikan meja ke keadaan acuan | Meminta pengelola menyalin data | Memfoto lembar sesi |

## A.4 Teks untuk komentar tugas (siap salin)

```
Pembagian peran slot Tim 17 (slot operator Jumat 13 Nov 2026, 10.00–10.30; uji purwarupa Selasa 8 Des 2026, 10.30–11.00):
- Operator perekam: Fiodora Alysa Juandi (123450051)
- Operator alat: Ginda Fajar Riadi Marpaung (123450103)
- Koordinator (pengganti koordinator partisipan; rencana tanpa partisipan manusia): Haikal Fransisko Simbolon (123450106)
- Pencatat kejadian + penjaga bingkai (dirangkap, tim 4 orang): Mia al Musdari (123450068)
Penjaga suara tidak diperlukan karena audio nonaktif.
Lembar sesi sudah disiapkan dan siap dibawa.
```

---

# Bagian B. Lembar Sesi (siap cetak)

> Cetak satu lembar per sesi (satu untuk slot operator, satu untuk slot otomatis). Tanpa partisipan manusia, jadi tidak ada formulir persetujuan dan ID samaran. Foto lembar ini setelah slot dan simpan bersama data.

## B.1 Identitas sesi

| Butir | Isian |
|---|---|
| Tim / judul | 17 / Taksiran kecepatan kipas dari video |
| Berkas rencana | `t17-kecepatan-kipas-video.yaml` (seed 1017) |
| Jenis sesi | ☑ Operator (percobaan, 13 Nov 10.00–10.30)  ☑ Otomatis (penuh, 33 menit) |
| Tanggal / jam mulai / jam selesai | 13 Nov 2026 / 10.10 / 10.40 |
| Nama folder sesi | `tim00/sesi-20261128-200001` |
| Pembimbing | Ade Lailani |
| Pengelola meja | Ardika Satria, S.Si.,M.Si. |
| Keadaan lampu ruang | Menyala |

## B.2 Peran pada sesi ini

| Peran | Nama |
|---|---|
| Operator perekam | Fiodora Alysa Juandi (`123450051`) |
| Operator alat | Ginda Fajar Riadi Marpaung (`123450103`) |
| Koordinator | Haikal Fransisko Simbolon (`123450106`) |
| Pencatat + penjaga bingkai | Mia al Musdari (`123450068`) |

## B.3 Checklist sebelum rekam

| ✓ | Butir |
|---|---|
| ☑ | Program harian dihentikan pengelola |
| ☑ | Berkas YAML final diserahkan (nama `t17-….yaml`, isi sama dengan versi disetujui) |
| ☑ | `python meja.py periksa`: ESP32, mikrofon, kamera terdeteksi |
| ☑ | Posisi benda cocok dengan foto acuan |
| ☑ | Tiang kamera (75 cm, miring 45°) tidak bergeser |
| ☑ | Bingkai bersih dari benda di luar rencana (tas, botol minum) |
| ☑ | Kipas terlihat jelas di bingkai, citra tidak gelap/buram |
| ☑ | Tidak ada cairan di dekat ESP32 dan laptop |
| ☑ | Uji satu kondisi dilakukan dan dicatat "uji" (bukan data) |

## B.3a Catatan sesi uji

| Nomor kondisi diuji | Hasil bingkai | Hasil instruksi layar | Catatan |
|---|---|---|---|
| | | | |

## B.4 Catatan gangguan

Tulis **nomor kondisi** persis seperti tampil di layar, mis. `[37/360]`.

| No | Nomor kondisi | Waktu | Jenis gangguan | Keterangan | Dikeluarkan? |
|---|---|---|---|---|---|
| 1 | [   /360] | | ☐ Bayangan/orang lewat ☐ Alat tersentuh ☐ Bingkai bergeser ☐ Kabel/alat lepas ☐ Lain | | ☐ Ya ☐ Tidak |
| 2 | [   /360] | | ☐ Bayangan/orang lewat ☐ Alat tersentuh ☐ Bingkai bergeser ☐ Kabel/alat lepas ☐ Lain | | ☐ Ya ☐ Tidak |
| 3 | [   /360] | | ☐ Bayangan/orang lewat ☐ Alat tersentuh ☐ Bingkai bergeser ☐ Kabel/alat lepas ☐ Lain | | ☐ Ya ☐ Tidak |
| 4 | [   /360] | | ☐ Bayangan/orang lewat ☐ Alat tersentuh ☐ Bingkai bergeser ☐ Kabel/alat lepas ☐ Lain | | ☐ Ya ☐ Tidak |
| 5 | [   /360] | | ☐ Bayangan/orang lewat ☐ Alat tersentuh ☐ Bingkai bergeser ☐ Kabel/alat lepas ☐ Lain | | ☐ Ya ☐ Tidak |
| 6 | [   /360] | | ☐ Bayangan/orang lewat ☐ Alat tersentuh ☐ Bingkai bergeser ☐ Kabel/alat lepas ☐ Lain | | ☐ Ya ☐ Tidak |
| 7 | [   /360] | | ☐ Bayangan/orang lewat ☐ Alat tersentuh ☐ Bingkai bergeser ☐ Kabel/alat lepas ☐ Lain | | ☐ Ya ☐ Tidak |
| 8 | [   /360] | | ☐ Bayangan/orang lewat ☐ Alat tersentuh ☐ Bingkai bergeser ☐ Kabel/alat lepas ☐ Lain | | ☐ Ya ☐ Tidak |

Bila gangguan berlangsung lama (mis. kabel tercabut): hentikan dengan Ctrl+C, data yang sudah terekam tetap disimpan, dan koordinasikan penjadwalan slot cadangan dengan pengelola meja.

## B.5 Pemeriksaan setelah slot

| ✓ | Butir |
|---|---|
| ☑ | `manifest.json` tertulis dan log terakhir berbunyi "Selesai" |
| ☑ | Data disalin pengelola ke flash disk tim dan cadangan meja |
| ☑ | Meja dikembalikan ke keadaan acuan (area objek kosong, pintu kotak tertutup) |
| ☑ | Lembar sesi difoto dan disimpan bersama data |
| ☑ | Data masuk repositori tim; `data/MANIFEST.json` (SHA-256 `label.csv`) ditulis |
| ☑ | Citra besar disimpan di penyimpanan tim, tautan dicatat di papan Workbench |

## B.6 Pemeriksaan mutu (hari yang sama)

| Pemeriksaan | Hasil | Catatan |
|---|---|---|
| Jumlah kondisi di `label.csv` (rencana: 360 = 18 × 20) | 360 | Data sudah tersedia di `label.csv` |
| Selang antar-frame di `kamera_index.csv` ≈ 0,1 detik | ☑ Ya ☐ Sering lebih | |
| Kelengkapan sensor (mis. IMU ≥ ±350 sampel/detik) | ☑ Baik ☐ Bermasalah | |
| Citra awal/tengah/akhir sesi: terang, fokus, bingkai tetap | ☑ Baik ☐ Bermasalah | |
| Plot sinyal per kondisi sesuai label (kipas menyala ≠ mati) | ☑ Sesuai ☐ Janggal | |
| Gangguan di lembar sesi sudah masuk daftar kondisi dikeluarkan | ☑ Ya ☐ Belum | |
| Ringkasan ditulis di `data/CATATAN-SESI.md` | ☑ Sudah | |

## B.7 Pengesahan

| Peran | Nama | Tanda tangan |
|---|---|---|
| Pencatat | Mia al Musdari (`123450068`) | |
| Pembimbing | Ade Lailani | |
| Pengelola meja | Ardika Satria, S.Si.,M.Si. | |
