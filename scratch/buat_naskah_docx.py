"""Membangun naskah demo Sprint 1 Tim 17 (.docx)."""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AKAR = Path(r"C:\Users\ginda fajar\workbench-workspace\deep-learning\Capstone-Deep-Learning-Tim-17")
OUT = AKAR / "reports" / "naskah_demo_sprint1_tim17.docx"
GAMBAR = AKAR / "scratch" / "gambar"

NAVY = RGBColor(0x12, 0x23, 0x3B)
ACCENT = RGBColor(0xB5, 0x6A, 0x14)
ABU = RGBColor(0x4A, 0x55, 0x68)
ABU_MUDA = RGBColor(0x6B, 0x77, 0x8C)

DOK = Document()

# ------------------------------------------------------------------ gaya dasar
sec = DOK.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.1)
sec.top_margin = Cm(1.9)
sec.bottom_margin = Cm(1.8)
sec.header_distance = Cm(0.9)
sec.footer_distance = Cm(0.9)

normal = DOK.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(10.5)
normal.font.color.rgb = RGBColor(0x22, 0x2A, 0x36)
normal.paragraph_format.space_after = Pt(5)
normal.paragraph_format.line_spacing = 1.13
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")

for nama, ukuran, warna, sebelum, sesudah in (
    ("Heading 1", 15, NAVY, 20, 8),
    ("Heading 2", 11.5, ACCENT, 12, 3),
    ("Heading 3", 10.5, NAVY, 9, 2),
):
    st = DOK.styles[nama]
    st.font.name = "Calibri"
    st.font.size = Pt(ukuran)
    st.font.bold = True
    st.font.color.rgb = warna
    st.paragraph_format.space_before = Pt(sebelum)
    st.paragraph_format.space_after = Pt(sesudah)
    st.paragraph_format.keep_with_next = True
    st.font.all_caps = False


def bayang(par, isi: str, garis: str | None = None, spasi: Cm = Cm(0.18)) -> None:
    pPr = par._p.get_or_add_pPr()
    if garis:
        bdr = OxmlElement("w:pBdr")
        for sisi in ("left", "top", "bottom", "right"):
            el = OxmlElement(f"w:{sisi}")
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "4")
            el.set(qn("w:space"), "4")
            el.set(qn("w:color"), garis)
            bdr.append(el)
        pPr.append(bdr)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), isi)
    pPr.append(shd)
    par.paragraph_format.left_indent = spasi
    par.paragraph_format.right_indent = Cm(0.1)
    par.paragraph_format.space_before = Pt(3)
    par.paragraph_format.space_after = Pt(7)


def isi_sel(cell, heks: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), heks)
    tcPr.append(shd)


def kode(teks: str, label: str = "PERINTAH") -> None:
    """Blok perintah monospace berlatar terang."""
    lab = DOK.add_paragraph()
    lab.paragraph_format.space_before = Pt(6)
    lab.paragraph_format.space_after = Pt(0)
    lab.paragraph_format.keep_with_next = True
    r = lab.add_run(label)
    r.font.size = Pt(7.5)
    r.font.bold = True
    r.font.color.rgb = ABU_MUDA
    r.font.name = "Calibri"
    for i, baris in enumerate(teks.split("\n")):
        p = DOK.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        run = p.add_run(baris if baris else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(8.5)
        run.element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        bayang(p, "F2F5F9", "D7DFEA")
        p.paragraph_format.space_after = Pt(0 if i < len(teks.split("\n")) - 1 else 8)


def keluaran(teks: str) -> None:
    lab = DOK.add_paragraph()
    lab.paragraph_format.space_before = Pt(2)
    lab.paragraph_format.space_after = Pt(0)
    lab.paragraph_format.keep_with_next = True
    r = lab.add_run("KELUARAN DI LAYAR")
    r.font.size = Pt(7.5)
    r.font.bold = True
    r.font.color.rgb = ABU_MUDA
    for baris in teks.split("\n"):
        p = DOK.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        run = p.add_run(baris if baris else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(0x1C, 0x2A, 0x3E)
        bayang(p, "EAEEF4", "C9D4E3")
    DOK.paragraphs[-1].paragraph_format.space_after = Pt(9)


def narasi(teks: str) -> None:
    p = DOK.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.4)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(7)
    r = p.add_run("Narasi. ")
    r.bold = True
    r.font.color.rgb = NAVY
    r2 = p.add_run(teks)
    r2.italic = True
    r2.font.color.rgb = RGBColor(0x2B, 0x33, 0x40)


def isi(teks: str, tebal_awal: str | None = None) -> None:
    p = DOK.add_paragraph()
    if tebal_awal:
        r = p.add_run(tebal_awal)
        r.bold = True
    p.add_run(teks)
    return p


def butir(teks: str, tebal: str | None = None, level: int = 0) -> None:
    p = DOK.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Cm(0.6 + 0.5 * level)
    if tebal:
        r = p.add_run(tebal)
        r.bold = True
    p.add_run(teks)


def tabel(judul_kolom: list[str], baris: list[list[str]], lebar: list[Cm] | None = None,
          ukuran: float = 9, garis_zebra: bool = True) -> None:
    t = DOK.add_table(rows=1, cols=len(judul_kolom))
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    t.autofit = False
    t.style = "Table Grid"
    hdr = t.rows[0].cells
    for i, judul in enumerate(judul_kolom):
        hdr[i].text = ""
        isi_sel(hdr[i], "12233B")
        p = hdr[i].paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(judul)
        r.bold = True
        r.font.size = Pt(ukuran)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        p.paragraph_format.left_indent = Cm(0)
    for i, isi_baris in enumerate(baris):
        sel = t.add_row().cells
        for j, nilai in enumerate(isi_baris):
            sel[j].text = ""
            if garis_zebra and i % 2 == 1:
                isi_sel(sel[j], "F4F6FA")
            p = sel[j].paragraphs[0]
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(1.5)
            r = p.add_run(nilai)
            r.font.size = Pt(ukuran)
            p.paragraph_format.left_indent = Cm(0)
    if lebar:
        t.autofit = False
        for i, w in enumerate(lebar):
            t.columns[i].width = w
        for baris_t in t.rows:
            for i, w in enumerate(lebar):
                baris_t.cells[i].width = w
    DOK.add_paragraph().paragraph_format.space_after = Pt(4)


def aturan() -> None:
    p = DOK.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    r = p.add_run("—" * 46)
    r.font.color.rgb = RGBColor(0xC9, 0xD4, 0xE3)
    r.font.size = Pt(8)


# ------------------------------------------------------------------ footer
footer = sec.footer
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
fr = fp.add_run("Tim 17 · Naskah Demo Sprint 1 · halaman ")
fr.font.size = Pt(8)
fr.font.color.rgb = ABU_MUDA
fld = OxmlElement("w:fldSimple")
fld.set(qn("w:instr"), "PAGE")
fp._p.append(fld)

# ------------------------------------------------------------------ kop dokumen
p = DOK.add_paragraph()
p.paragraph_format.space_after = Pt(0)
r = p.add_run("CAPSTONE DEEP LEARNING 2026 · PROGRAM STUDI SAINS DATA ITERA")
r.font.size = Pt(8.5)
r.font.bold = True
r.font.color.rgb = ACCENT

p = DOK.add_paragraph()
p.paragraph_format.space_before = Pt(4)
p.paragraph_format.space_after = Pt(2)
r = p.add_run("Naskah dan Langkah Demo per Anggota")
r.font.size = Pt(24)
r.font.bold = True
r.font.color.rgb = NAVY

p = DOK.add_paragraph()
p.paragraph_format.space_after = Pt(2)
r = p.add_run("Tim 17 — Taksiran Kecepatan Kipas dari Video")
r.font.size = Pt(13)
r.font.color.rgb = RGBColor(0x33, 0x44, 0x5C)

p = DOK.add_paragraph()
p.paragraph_format.space_after = Pt(10)
r = p.add_run("Demo Sprint 1 · empat pembicara · ± 9 menit · repositori Capstone-Deep-Learning-Tim-17")
r.font.size = Pt(9.5)
r.font.color.rgb = ABU_MUDA

tabel(
    ["Butir", "Keterangan"],
    [
        ["Kasus", "Menaksir duty PWM kipas (0–100 %) dari klip 10 bingkai kamera 10 fps"],
        ["Jenis tugas", "Regresi satu nilai; metrik utama MAE (% duty)"],
        ["Data", "Sesi meja sesi-20261120-095538, 20 Nov 2026 09.55–10.28 (360 kondisi)"],
        ["Anggota", "Fiodora Alysa Juandi (123450051) · Mia al Musdari (123450068) · "
                    "Haikal Fransisko Simbolon (123450106) · Ginda Fajar Riadi Marpaung (123450103)"],
        ["Pembimbing", "Ade Lailani"],
        ["Folder kerja demo", r"sprint\sprint-1 (semua perintah di bawah dijalankan dari folder ini)"],
        ["Keluaran yang dibandingkan", "TL 12,4 · CNN 14,4 · RNN 14,4 · non-DL 19,3 · AE 24,8 · "
                                       "penebak rata-rata 27,9 (MAE validasi, % duty)"],
    ],
    lebar=[Cm(4.2), Cm(12.5)],
    ukuran=9,
)

# ------------------------------------------------------------------ rundown
DOK.add_heading("Rundown demo", level=1)
tabel(
    ["Waktu", "Pembicara", "Isi", "Yang ditampilkan"],
    [
        ["0.00–2.30", "Fiodora Alysa Juandi\n(123450051)", "Pembukaan, data, mutu data, protokol, hasil CNN",
         "Struktur folder · MANIFEST · mutu-data.md · PROTOKOL.md · catatan + metrics CNN", ],
        ["2.30–4.15", "Mia al Musdari\n(123450068)", "Implementasi dan hasil Autoencoder",
         "catatan-ae · metrics AE", ],
        ["4.15–6.15", "Haikal Fransisko Simbolon\n(123450106)", "Implementasi dan hasil RNN (CNN–LSTM)",
         "catatan-rnn · metrics RNN", ],
        ["6.15–9.00", "Ginda Fajar Riadi Marpaung\n(123450103)",
         "Transfer learning, pembanding non-DL, tabel komparasi, integrasi, pengujian, penutup",
         "catatan-tl · metrics TL · non-dl · hasil_komparasi.md · run_all.py · pytest"],
    ],
    lebar=[Cm(2.0), Cm(3.7), Cm(6.3), Cm(4.8)],
    ukuran=8.2,
)

# ------------------------------------------------------------------ persiapan
DOK.add_heading("Persiapan sebelum demo (5 menit sebelum tampil)", level=1)
butir("buka terminal di folder sprint\\sprint-1 — semua perintah mengandaikan posisi ini;", "Posisi terminal: ")
butir("pastikan data sesi ada di sprint\\sprint-1\\data\\sesi-20261120-095538 (salin atau junction dari data/ "
      "di akar repo). Tanpa folder ini, tes yang memakai data akan dilewati dan metrik tidak dapat dihitung ulang;",
      "Data: ")
butir("python -m pip install -r requirements.txt (sekali saja; di dalamnya ada pytest>=8, torch, scikit-learn, "
      "pillow);", "Dependensi: ")
butir("perbesar font terminal (Consolas 16–18 pt) dan rapikan lebar jendela agar keluaran JSON tidak terpotong;",
      "Tampilan: ")
butir("jalankan sekali sebelum tampil: python -m pytest tests/test_t17.py -q dan python run_all.py --help. "
      "Putaran pertama lambat karena cache klip dibangun (data\\cache); putaran kedua cepat.", "Uji kering: ")
butir("setiap anggota membuka slide-nya sendiri; pengganti pembicara: 051 → 103, 068 → 106, 106 → 068, 103 → 051.",
      "Slide: ")

DOK.add_paragraph().paragraph_format.space_after = Pt(2)
isi("Aturan penulisan naskah. Blok PERINTAH adalah yang diketik di terminal. Blok KELUARAN DI LAYAR adalah "
    "teks yang muncul — tidak perlu dibaca, cukup ditunjuk. Teks Narasi dibaca apa adanya; kalimat dalam "
    "kurung siku bersifat pilihan bila waktu mepet.", "Cara membaca naskah. ")

# ================================================================== ORANG 1
DOK.add_heading("Orang 1 — Pembukaan, data, protokol, dan CNN", level=1)
p = DOK.add_paragraph()
r = p.add_run("Fiodora Alysa Juandi (123450051) · pembicara 1 · ± 2 menit 30 detik · slide 1–8")
r.font.size = Pt(9)
r.font.color.rgb = ABU

DOK.add_heading("A. Perkenalan diri", level=2)
narasi("Selamat pagi. Perkenalkan, nama saya Fiodora Alysa Juandi, NIM 123450051. Pada Capstone Deep Learning "
       "Tim 17 saya bertanggung jawab pada jalur CNN — model konvolusi tiga dimensi yang membaca urutan bingkai "
       "video — dan pada pengambilan data saya bertugas sebagai operator perekam. Judul kasus kami: taksiran "
       "kecepatan kipas dari video. Hari ini kami memperlihatkan pekerjaan Sprint 1, mulai dari pemeriksaan data, "
       "protokol, implementasi empat jalur model, sampai hasil evaluasi dan batas yang kami temukan.")

DOK.add_heading("B. Tunjukkan struktur folder Sprint 1", level=2)
kode("Get-ChildItem | Select-Object Mode, Name\nGet-ChildItem models | Select-Object Name".replace("\n", "\n"))
narasi("Seluruh pekerjaan Sprint 1 ada di satu folder. Isinya: catatan kerja, data dan manifest, empat folder "
       "model beserta pembanding non-deep-learning, laporan, hasil, kode protokol, tes, dan berkas sprint. "
       "Yang penting untuk demo ini ada tiga: models, results, dan reports.")

DOK.add_heading("C. Tampilkan manifest data", level=2)
kode('python -c "import json; d=json.load(open(\'data/MANIFEST.json\',encoding=\'utf-8\')); '
     'b=list(d[\'berkas\']); print(\'Jumlah berkas:\', len(b)); '
     'print(\'Bingkai kamera:\', sum(\'/kamera/\' in k for k in b)); '
     'print(\'Berkas tabular:\', [k.split(\'/\')[-1] for k in b if \'/kamera/\' not in k])"')
keluaran("Jumlah berkas: 19816\n"
         "Bingkai kamera: 19810\n"
         "Berkas tabular: ['aktuator.csv', 'daya.csv', 'kamera_index.csv', 'label.csv', 'log.txt', 'rencana.yaml']")
narasi("Data kami satu sesi meja: 19.810 bingkai kamera ditambah enam berkas tabular. Manifest menyimpan "
       "SHA-256 setiap berkas dan sidik data ac4b9ac3fc7d10f3063967af0dcc35b4, sehingga semua anggota memakai "
       "isi data yang sama persis. Sesi berlangsung 33 menit dengan 360 kondisi yang urutannya diacak.")

DOK.add_heading("D. Tampilkan pemeriksaan mutu data", level=2)
kode("Get-Content reports/mutu-data.md")
isi("Tunjukkan hanya tabel arus kipas, tabel energi beda-bingkai, dan bagian Temuan.", "Petunjuk: ")
narasi("Pemeriksaan mutu memberi tiga temuan. Pertama, kipas mengikuti perintah: arus naik dari nol ke 246,8 "
       "miliampere seiring duty, jadi label duty sah. Kedua, energi beda-bingkai justru turun saat duty naik — "
       "dari 16,3 pada duty 32 menjadi 4,3 pada duty 224 — karena pada 10 fps bilah yang cepat kabur merata. "
       "Ketiga, kondisi lima detik terlalu pendek: 95 klip berlabel duty 0 tetapi kipasnya masih berputar sisa. "
       "Dua hal terakhir inilah yang nanti membatasi semua model kami.")

DOK.add_heading("E. Tampilkan protokol evaluasi", level=2)
kode("Get-Content src/protokol/PROTOKOL.md")
narasi("Protokolnya sudah dibekukan. Masukannya klip 10 bingkai berurutan di detik 2 sampai 5, dipotong ke daerah "
       "kipas, RGB 64 kali 64, ditumpuk menjadi 30 kanal. Pemisahan memakai satuan ulangan, bukan acak per klip, "
       "supaya tiga klip dari satu kondisi tidak pernah terbelah antara latih dan uji. Hasilnya 633 klip latih, "
       "216 validasi, 214 uji. Metrik utamanya MAE dalam persen duty, dan data uji hanya disentuh sekali di "
       "sprint terakhir. Yang belum kami pakai: baseline ridge bawaan starter, karena 122.880 fitur per klip "
       "tidak muat memori laptop — sebagai gantinya kami memakai penebak rata-rata dan pembanding non-DL.")

DOK.add_heading("F. Tampilkan model CNN dan hasilnya", level=2)
kode("Get-Content models/contoh-cnn/catatan.md\nGet-Content results/contoh-cnn/metrics.json")
keluaran('{\n'
         '  "metrik": { "val_rmse": 20.647104, "val_mae": 14.363683, "val_r2": 0.592247 },\n'
         '  "seed": 1, "model": "cnn", "n_val": 216, "durasi_detik": 50.2,\n'
         '  "data_hash": "ac4b9ac3fc7d10f3063967af0dcc35b4", "perangkat": "cpu laptop"\n'
         '}')
narasi("Jalur saya adalah CNN kecil atas sepuluh bingkai yang ditumpuk sebagai kanal. Model dilatih 25 epoch "
       "dengan AdamW, laju 2 kali 10 pangkat minus 3, dan 249.089 parameter. Hasil validasi: MAE 14,36 persen "
       "duty, RMSE 20,65, R kuadrat 0,59, selesai dalam 50 detik di CPU laptop. Model ini bagus di duty rendah — "
       "galat 9,5 persen pada duty 32 — tetapi meleset 32,4 persen pada duty 255. Dengan kata lain, batasnya "
       "bukan kapasitas jaringan, melainkan informasi yang memang tidak ada di bingkai yang kabur. "
       "Selanjutnya, jalur Autoencoder akan dijelaskan oleh Mia.")

# ================================================================== ORANG 2
DOK.add_heading("Orang 2 — Implementasi dan hasil Autoencoder", level=1)
p = DOK.add_paragraph()
r = p.add_run("Mia al Musdari (123450068) · pembicara 2 · ± 1 menit 45 detik · slide 9")
r.font.size = Pt(9)
r.font.color.rgb = ABU

DOK.add_heading("A. Perkenalan diri", level=2)
narasi("Terima kasih, Fiodora. Perkenalkan, nama saya Mia al Musdari, NIM 123450068. Di Tim 17 saya mengerjakan "
       "jalur Autoencoder dan bertugas sebagai pencatat kejadian sekaligus penjaga bingkai saat pengambilan data. "
       "Saya akan memperlihatkan bagaimana Autoencoder dipakai sebagai penyandi fitur, lalu hasil validasinya.")

DOK.add_heading("B. Tampilkan catatan model dan hasilnya", level=2)
kode("Get-Content models/contoh-ae/catatan.md\nGet-Content results/contoh-ae/metrics.json")
keluaran('{\n'
         '  "metrik": { "val_rmse": 29.815034, "val_mae": 24.782634, "val_r2": 0.149745 },\n'
         '  "seed": 1, "model": "ae", "n_val": 216, "durasi_detik": 52.5,\n'
         '  "data_hash": "ac4b9ac3fc7d10f3063967af0dcc35b4", "perangkat": "cpu laptop"\n'
         '}')
narasi("Autoencoder konvolusi kami merekonstruksi klip 30 kali 64 kali 64 selama 25 epoch. Setelah itu encoder "
       "dibekukan, dan kepala regresi kecil dari laten 32 dimensi dilatih 30 epoch untuk menaksir duty. "
       "Totalnya 48.001 parameter dan hanya 52 detik pelatihan, tetapi hasilnya MAE 24,78 persen duty dengan "
       "R kuadrat 0,15 — praktis setara penebak rata-rata yang MAE-nya 27,9.")
narasi("Bacaan kami begini. Rekonstruksi didominasi bentuk kipas dan dinding yang sama di semua klip; tingkat "
       "kabur bilah tidak tersimpan di laten. Karena itu taksiran model hampir datar di sekitar 50 persen untuk "
       "duty 96 sampai 255. Ini kegagalan yang informatif: untuk kasus ini, laten yang hanya dilatih untuk "
       "merekonstruksi bingkai belum tentu laten yang berguna untuk menaksir kecepatan. Selanjutnya, jalur RNN "
       "akan dijelaskan oleh Haikal.")

# ================================================================== ORANG 3
DOK.add_heading("Orang 3 — Implementasi dan hasil RNN", level=1)
p = DOK.add_paragraph()
r = p.add_run("Haikal Fransisko Simbolon (123450106) · pembicara 3 · ± 2 menit · slide 10")
r.font.size = Pt(9)
r.font.color.rgb = ABU

DOK.add_heading("A. Perkenalan diri", level=2)
narasi("Terima kasih. Nama saya Haikal Fransisko Simbolon, NIM 123450106. Saya mengerjakan jalur RNN dan bertugas "
       "sebagai koordinator tim — termasuk berhubungan dengan pengelola meja dan memastikan data tersalin aman. "
       "Model saya menggabungkan CNN per bingkai dengan LSTM untuk membaca urutan waktunya.")

DOK.add_heading("B. Tampilkan catatan model dan hasilnya", level=2)
kode("Get-Content models/contoh-rnn/catatan.md\nGet-Content results/contoh-rnn/metrics.json")
keluaran('{\n'
         '  "metrik": { "val_rmse": 20.991704, "val_mae": 14.411969, "val_r2": 0.578523 },\n'
         '  "seed": 1, "model": "rnn", "n_val": 216, "durasi_detik": 172.9,\n'
         '  "data_hash": "ac4b9ac3fc7d10f3063967af0dcc35b4", "perangkat": "cpu laptop"\n'
         '}')
narasi("Alurnya: setiap bingkai dilewatkan CNN yang bobotnya dibagi bersama, hasilnya menjadi 10 langkah "
       "masukan LSTM 64 unit, lalu satu keluaran duty. Total 57.041 parameter, 25 epoch, 173 detik. "
       "Hasilnya MAE 14,41 persen duty, RMSE 20,99, R kuadrat 0,58 — praktis sama dengan CNN, "
       "padahal parameternya seperempatnya dan waktunya tiga kali lebih lama.")
narasi("Mengapa urutan tidak menolong? Karena pada duty tinggi, bingkai berurutan hampir identik: bilah sudah "
       "kabur merata, jadi tidak ada gerak yang bisa diikuti LSTM. Gerak antarbingkai hanya terbaca pada duty "
       "rendah. Ini juga yang membuat galat duty 255 masih 27,9 persen. Pelajaran untuk Sprint 2: fps atau "
       "pajanan kamera harus dinaikkan lebih dulu sebelum arsitektur temporal yang lebih rumit dicoba.")

DOK.add_heading("C. Tunjukkan berkas hasil", level=2)
kode("Get-ChildItem results/contoh-rnn | Select-Object Name")
keluaran("metrics.json\ntambahan.json")
narasi("Setiap jalur menyimpan metrics.json — angka resmi yang dibaca tabel komparasi — dan tambahan.json "
       "berisi riwayat epoch, prediksi, dan biaya komputasi. Dengan begitu hasil dapat diperiksa ulang tanpa "
       "melatih dari awal. Berikutnya, jalur Transfer Learning, pembanding non-DL, dan komparasi seluruh model "
       "akan dijelaskan oleh Ginda.")

# ================================================================== ORANG 4
DOK.add_heading("Orang 4 — Transfer learning, pembanding non-DL, komparasi, integrasi, dan pengujian", level=1)
p = DOK.add_paragraph()
r = p.add_run("Ginda Fajar Riadi Marpaung (123450103) · pembicara 4 · ± 2 menit 45 detik · slide 11–17")
r.font.size = Pt(9)
r.font.color.rgb = ABU

DOK.add_heading("A. Perkenalan diri", level=2)
narasi("Terima kasih. Nama saya Ginda Fajar Riadi Marpaung, NIM 123450103. Saya mengerjakan jalur Transfer "
       "Learning dan bertugas sebagai penjaga data dan evaluasi — artinya saya yang menjaga protokol tetap "
       "dipatuhi. Saya akan memperlihatkan model TL, pembanding non-deep-learning, tabel komparasi seluruh model, "
       "cara menjalankan ulang semuanya, dan pengujian otomatisnya.")

DOK.add_heading("B. Tampilkan implementasi dan hasil Transfer Learning", level=2)
kode("Get-Content models/contoh-tl/catatan.md\nGet-Content results/contoh-tl/metrics.json")
keluaran('{\n'
         '  "metrik": { "val_rmse": 20.213984, "val_mae": 12.392803, "val_r2": 0.609175 },\n'
         '  "seed": 1, "model": "tl", "n_val": 216, "durasi_detik": 316.2,\n'
         '  "data_hash": "ac4b9ac3fc7d10f3063967af0dcc35b4", "perangkat": "cpu laptop"\n'
         '}')
narasi("Jalur TL memakai MobileNetV3-Small pralatih ImageNet. Sepuluh bingkai dipadatkan lewat adaptor satu kali "
       "satu yang dipelajari menjadi tiga kanal, gambar diperbesar ke 128 piksel, lalu kepala satu keluaran "
       "menaksir duty terstandar. Sepuluh epoch dengan AdamW, laju 5 kali 10 pangkat minus 4, epoch terbaik ke-7, "
       "1,5 juta parameter. Hasilnya yang terbaik di tim: MAE 12,39 persen duty, RMSE 20,21, R kuadrat 0,61. "
       "Kalau klip yang kipasnya masih berputar sisa dikeluarkan, MAE-nya turun ke 11,3.")
narasi("Keunggulannya masuk akal: fitur ImageNet sudah mengenali bentuk, tepi, dan tekstur, sehingga yang perlu "
       "dipelajari tinggal seberapa kabur bilahnya. Kelemahannya dua. Waktunya paling lama, 316 detik, dan "
       "latensinya 38,5 milidetik — jauh di atas CNN yang 0,8 milidetik. Model ini juga masih menyamakan duty 224 "
       "dan 255: taksirannya 84,8 untuk keduanya.")

DOK.add_heading("C. Tampilkan pembanding non-deep-learning", level=2)
kode("Get-Content models/non-dl/catatan.md\nGet-Content results/non-dl/metrics.json")
keluaran('{\n'
         '  "metrik": { "val_rmse": 24.694683, "val_mae": 19.257724, "val_r2": 0.416709 },\n'
         '  "seed": 1, "model": "non-dl-fitur4", "n_val": 216, "durasi_detik": 0.4\n'
         '}')
narasi("Sebagai pembanding wajib, kami memakai energi beda-bingkai — rata-rata selisih mutlak antara bingkai "
       "berurutan — lalu regresi linear. Rencana awal kami hanya energi, MAE-nya 25,3. Dengan tiga fitur tambahan "
       "(log energi, simpangan temporal, dan tekstur) hasilnya membaik ke 19,26 persen duty, tanpa GPU dan dalam "
       "0,4 detik. Koefisien energinya negatif, sesuai temuan mutu data: makin cepat kipas, makin kecil energi "
       "beda-bingkainya.")

DOK.add_heading("D. Tampilkan komparasi seluruh model", level=2)
kode("Get-Content reports/hasil_komparasi.md")
tabel(
    ["Jalur", "MAE", "RMSE", "R²", "Parameter", "Latensi", "Durasi"],
    [
        ["TL (MobileNetV3-Small)", "12,4", "20,2", "0,61", "1.518.974", "38,5 ms", "316 s"],
        ["CNN (10 bingkai ditumpuk)", "14,4", "20,6", "0,59", "249.089", "0,8 ms", "50 s"],
        ["RNN (CNN–LSTM)", "14,4", "21,0", "0,58", "57.041", "2,3 ms", "173 s"],
        ["Non-DL (energi + 3 fitur)", "19,3", "24,7", "0,42", "4 koefisien", "—", "< 1 s"],
        ["AE (penyandi dibekukan)", "24,8", "29,8", "0,15", "48.001", "0,3 ms", "52 s"],
        ["Penebak rata-rata latih", "27,9", "—", "—", "—", "—", "—"],
    ],
    lebar=[Cm(5.0), Cm(1.6), Cm(1.7), Cm(1.3), Cm(2.6), Cm(1.8), Cm(1.6)],
    ukuran=8.5,
)
narasi("Ringkasnya: TL terbaik dengan MAE 12,4 persen duty, lalu CNN dan RNN hampir seri di 14,4, non-DL 19,3, "
       "dan AE 24,8. Semua model deep learning mengalahkan penebak rata-rata 27,9 — tetapi tidak satu pun turun di "
       "bawah 10 persen. Perhatikan juga kolom parameter dan latensi: TL enam kali lebih besar dan 48 kali "
       "lebih lambat daripada CNN, untuk selisih MAE dua persen duty. Untuk laptop meja, itu pertukaran yang "
       "perlu dibicarakan, bukan otomatis diterima.")

DOK.add_heading("E. Tampilkan integrasi repositori", level=2)
kode("python run_all.py --help")
keluaran("usage: run_all.py [-h] [--seeds SEEDS [SEEDS ...]] [--final]\n"
         "                  [--hanya [HANYA ...]] [--tanpa-baseline]\n\n"
         "options:\n"
         "  -h, --help            show this help message and exit\n"
         "  --seeds SEEDS [SEEDS ...]\n"
         "  --final\n"
         "  --hanya [HANYA ...]   folder model tertentu saja\n"
         "  --tanpa-baseline")
narasi("Seluruh jalur dijalankan lewat satu perintah, python run_all.py. Perintah ini menjalankan baseline, "
       "lalu setiap model untuk seed yang diminta, dan merakit tabel komparasi otomatis dari metrics.json. "
       "Dengan --hanya kita bisa menjalankan satu jalur saja, dan dengan --final evaluasi data uji dijalankan "
       "sekali di sprint terakhir. Artinya angka di laporan tidak diketik manual.")

DOK.add_heading("F. Tampilkan pengujian otomatis", level=2)
kode("python -m pytest tests/test_t17.py -v")
keluaran("tests/test_t17.py::test_persen_duty PASSED\n"
         "tests/test_t17.py::test_metrik_per_taraf PASSED\n"
         "tests/test_t17.py::test_ulangan_terpisah_dan_seimbang PASSED\n"
         "tests/test_t17.py::test_target_acak_tidak_lebih_baik_dari_rata_rata PASSED\n\n"
         "4 passed")
narasi("Ada empat tes. Pertama, konversi duty ke persen. Kedua, metrik per taraf duty. Ketiga, pemisahan per "
       "ulangan — memastikan tidak ada ulangan yang muncul di dua bagian sekaligus dan tiap bagian tetap memuat "
       "sembilan taraf duty. Keempat, uji target acak: bila target diacak, model tidak boleh lebih baik daripada "
       "penebak rata-rata. Tes keempat ini yang membuat kami percaya angka MAE tadi bukan kebetulan.")

DOK.add_heading("G. Penutup", level=2)
narasi("Sebagai kesimpulan, Sprint 1 menghasilkan empat jalur deep learning, satu pembanding non-DL, satu "
       "protokol yang dibekukan, pemeriksaan mutu data, dan pengujian otomatis. Batasnya harus kami sebut jujur: "
       "semua angka masih seed 1 pada data validasi, dan data uji belum pernah disentuh. Dua batas terbesar datang "
       "dari rekaman, bukan dari model — bilah yang kabur pada duty tinggi dan kipas yang belum berhenti pada "
       "kondisi duty 0. Untuk Sprint 2 kami merencanakan kondisi lebih panjang, fps atau pajanan lebih tinggi, "
       "laporan 3 seed, dua ablasi per jalur, dan klasifikasi sembilan taraf sebagai pembanding regresi.")
narasi("Demikian demo Sprint 1 dari Tim 17. Terima kasih.")

# ------------------------------------------------------------------ lampiran
DOK.add_page_break()
DOK.add_heading("Lampiran A — Daftar perintah demo (salin-tempel)", level=1)
kode("""cd sprint\\sprint-1

# Orang 1
Get-ChildItem | Select-Object Mode, Name
python -c "import json; d=json.load(open('data/MANIFEST.json',encoding='utf-8')); b=list(d['berkas']); print('Jumlah berkas:', len(b)); print('Bingkai kamera:', sum('/kamera/' in k for k in b)); print('Berkas tabular:', [k.split('/')[-1] for k in b if '/kamera/' not in k])"
Get-Content reports/mutu-data.md
Get-Content src/protokol/PROTOKOL.md
Get-Content models/contoh-cnn/catatan.md
Get-Content results/contoh-cnn/metrics.json

# Orang 2
Get-Content models/contoh-ae/catatan.md
Get-Content results/contoh-ae/metrics.json

# Orang 3
Get-Content models/contoh-rnn/catatan.md
Get-Content results/contoh-rnn/metrics.json
Get-ChildItem results/contoh-rnn | Select-Object Name

# Orang 4
Get-Content models/contoh-tl/catatan.md
Get-Content results/contoh-tl/metrics.json
Get-Content models/non-dl/catatan.md
Get-Content results/non-dl/metrics.json
Get-Content reports/hasil_komparasi.md
python run_all.py --help
python -m pytest tests/test_t17.py -v""")

DOK.add_heading("Lampiran B — Peta berkas yang dipakai di demo", level=1)
tabel(
    ["Berkas", "Isi", "Dipakai oleh"],
    [
        ["data/MANIFEST.json", "19.816 berkas sesi + SHA-256 tiap berkas", "Orang 1"],
        ["reports/mutu-data.md", "Arus kipas, energi beda-bingkai, putaran sisa, pengaruh lampu", "Orang 1"],
        ["src/protokol/PROTOKOL.md", "Protokol beku: masukan, split, metrik, anggaran", "Orang 1"],
        ["models/contoh-{cnn,ae,rnn,tl}/catatan.md", "Pengaturan, bacaan hasil, rencana Sprint 2 tiap jalur", "1–4"],
        ["results/contoh-*/metrics.json", "MAE, RMSE, R², seed, durasi, data_hash", "1–4"],
        ["results/contoh-*/tambahan.json", "Riwayat epoch, prediksi, biaya komputasi", "2–4"],
        ["reports/hasil_komparasi.md", "Tabel komparasi otomatis dari run_all.py", "Orang 4"],
        ["reports/kesalahan.md", "MAE per taraf duty, per lampu, dan pada klip putaran sisa", "Orang 4"],
        ["run_all.py", "Satu perintah menjalankan semua model dan merakit tabel", "Orang 4"],
        ["tests/test_t17.py", "Empat tes protokol dan uji target acak", "Orang 4"],
    ],
    lebar=[Cm(5.4), Cm(8.4), Cm(2.4)],
    ukuran=8.5,
)

DOK.add_heading("Lampiran C — Peta slide (deck 17 slide, catatan pembicara ada di tiap slide)", level=1)
tabel(
    ["Slide", "Isi", "Pembicara"],
    [
        ["1", "Sampul: judul, tim, peran", "1"],
        ["2", "Kasus: apa yang ditaksir dan mengapa layak", "1"],
        ["3", "Data: 360 kondisi, 19.810 bingkai, 1.063 klip, split", "1"],
        ["4", "Sembilan taraf duty — bukti kabur merata", "1"],
        ["5", "Mutu data: arus, energi beda-bingkai, putaran sisa", "1"],
        ["6", "Protokol: pemisahan, metrik, anggaran, data uji", "1"],
        ["7", "Alur: bingkai → ROI → tumpukan → model → duty", "1"],
        ["8", "Hasil CNN (MAE 14,4)", "1"],
        ["9", "Hasil Autoencoder (MAE 24,8)", "2"],
        ["10", "Hasil RNN CNN–LSTM (MAE 14,4)", "3"],
        ["11", "Hasil transfer learning (MAE 12,4)", "4"],
        ["12", "Pembanding non-DL (MAE 19,3)", "4"],
        ["13", "Tabel komparasi enam baris", "4"],
        ["14", "MAE per taraf duty — dua taraf tertinggi", "4"],
        ["15", "Reproduksibilitas: run_all, empat tes, data_hash", "4"],
        ["16", "Batas yang diakui dan rencana Sprint 2", "4"],
        ["17", "Penutup dan tanya jawab", "4"],
    ],
    lebar=[Cm(1.5), Cm(13.2), Cm(2.1)],
    ukuran=8.5,
)

DOK.add_heading("Lampiran D — Antisipasi pertanyaan penguji", level=1)
tanya = [
    ("Mengapa metrik utamanya MAE, bukan RMSE?",
     "MAE sejalan dengan losses yang kami pakai (L1) dan mudah dibaca dalam satuan persen duty: galat 12,4 berarti "
     "rata-rata meleset 12,4 poin duty. RMSE tetap dilaporkan karena lebih peka pada galat besar — dan di tabel "
     "kami RMSE memang lebih tinggi dari MAE, tanda ada beberapa klip yang meleset jauh."),
    ("Kalau data uji belum disentuh, bagaimana Anda tahu model tidak sekadar menghafal?",
     "Tiga hal: split per ulangan sehingga klip satu kondisi tidak terbelah, tes pemisahan yang memastikan tidak "
     "ada ulangan di dua bagian, dan uji target acak yang memastikan model kalah dari penebak rata-rata bila "
     "hubungan masukan–target dirusak. Data uji sendiri baru dibuka sekali di sprint terakhir."),
    ("Mengapa TL menang padahal MobileNetV3-Small dilatih pada ImageNet, bukan kipas?",
     "Yang dipakai adalah fitur umumnya: tepi, tekstur, dan bentuk. Adaptor 1×1 yang dipelajari memadatkan 10 "
     "bingkai menjadi 3 kanal, sehingga model belajar 'seberapa kabur' bilah — sinyal yang persis berkorelasi "
     "dengan duty pada rekaman kami. Ini interpretasi, bukan bukti kausal; buktinya ada di ablasi Sprint 2."),
    ("Kenapa AE sangat buruk?",
     "Karena objektifnya merekonstruksi bingkai, bukan menaksir kecepatan. Bingkai berbeda duty tetap punya bentuk "
     "kipas dan dinding yang sama, jadi laten 32 dimensi menyimpan bentuk, bukan tingkat kabur. MAE-nya 24,8, "
     "hampir setara penebak rata-rata 27,9 — kegagalan yang kami laporkan apa adanya."),
    ("R² 0,61 itu rendah atau tinggi?",
     "Untuk regresi 0–100 persen duty dengan kebingungan di taraf atas, 0,61 berarti model menjelaskan 61 persen "
     "ragam. Rendah bila dibandingkan target ideal, tetapi cukup untuk menunjukkan sinyal nyata: penebak rata-rata "
     "memberi R² nol. Yang menahan kami adalah dua taraf tertinggi yang hampir tidak terbedakan."),
    ("Kenapa hanya satu seed?",
     "Sprint 1 memang menjanjikan kerangka tiap jalur dan hasil seed 1; tiga seed dan dua ablasi per jalur "
     "dijadwalkan Sprint 2 beserta evaluasi data uji. Kami tidak melaporkan rerata ± simpangan baku karena belum "
     "punya datanya."),
    ("Apa yang akan Anda ubah pada rekaman, bukan pada model?",
     "Tiga hal: kondisi lebih panjang atau jeda berhenti sebelum duty 0, fps atau pajanan lebih pendek agar bilah "
     "tidak kabur, dan penanda pada satu bilah untuk mengukur putaran. Dua batas terbesar kami berasal dari "
     "rekaman, bukan dari arsitektur."),
]
for i, (q, a) in enumerate(tanya, 1):
    p = DOK.add_paragraph()
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(1)
    r = p.add_run(f"{i}. {q}")
    r.bold = True
    r.font.color.rgb = NAVY
    p2 = DOK.add_paragraph()
    p2.paragraph_format.left_indent = Cm(0.45)
    p2.paragraph_format.space_after = Pt(3)
    p2.add_run(a)

DOK.add_heading("Lampiran E — Checklist hari-H", level=1)
tabel(
    ["✓", "Butir", "Pemilik"],
    [
        ["☐", "Terminal dibuka di sprint\\sprint-1, font diperbesar, jendela tidak terpotong", "Semua"],
        ["☐", "requirements.txt terpasang (pytest, torch, scikit-learn, pillow)", "Ginda"],
        ["☐", "Cache klip sudah terbangun: jalankan pytest sekali di rumah", "Haikal"],
        ["☐", "Deck terbuka di slide 1; catatan pembicara muncul di mode presenter", "Fiodora"],
        ["☐", "Naskah tercetak untuk empat pembicara (halaman 2–7)", "Mia"],
        ["☐", "Timer 9 menit terpasang; pembatas waktu tiap peralihan disepakati", "Haikal"],
        ["☐", "Layar cadangan: PDF naskah dan PDF deck ada di flash disk", "Ginda"],
        ["☐", "Satu latihan penuh sebelum tampil, sekali dengan timer", "Semua"],
    ],
    lebar=[Cm(1.0), Cm(13.4), Cm(2.4)],
    ukuran=8.8,
)

DOK.add_paragraph().paragraph_format.space_after = Pt(6)
p = DOK.add_paragraph()
r = p.add_run("Semua angka pada naskah ini diambil dari results/*/metrics.json dan reports/*.md di folder "
              "sprint/sprint-1; tidak ada angka yang dibulatkan ke atas.")
r.font.size = Pt(8.5)
r.italic = True
r.font.color.rgb = ABU_MUDA

DOK.save(OUT)
print("tersimpan:", OUT)
