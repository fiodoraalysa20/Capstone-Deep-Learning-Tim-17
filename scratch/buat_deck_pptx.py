"""Membangun deck demo Sprint 1 Tim 17 (.pptx)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt
from lxml import etree

AKAR = Path(r"C:\Users\ginda fajar\workbench-workspace\deep-learning\Capstone-Deep-Learning-Tim-17")
GAMBAR = AKAR / "scratch" / "gambar"
OUT = AKAR / "reports" / "deck_demo_sprint1_tim17.pptx"

NAVY = RGBColor(0x12, 0x23, 0x3B)
INK = RGBColor(0x1E, 0x2A, 0x38)
MUTED = RGBColor(0x6B, 0x77, 0x8C)
LINE = RGBColor(0xDD, 0xD8, 0xCC)
CREAM = RGBColor(0xF8, 0xF6, 0xF1)
AMBER = RGBColor(0xD9, 0x83, 0x24)
AMBER_DARK = RGBColor(0xA8, 0x60, 0x14)
AMBER_SOFT = RGBColor(0xF4, 0xE6, 0xD3)
BLUE_SOFT = RGBColor(0xE1, 0xE8, 0xF2)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PALE = RGBColor(0xB9, 0xC2, 0xD0)

FONT = "Segoe UI"
FONT_DISPLAY = "Segoe UI"

PRES = Presentation()
PRES.slide_width = Inches(13.333)
PRES.slide_height = Inches(7.5)
BLANK = PRES.slide_layouts[6]


# ------------------------------------------------------------------ utilitas
def tambah(bg: RGBColor = CREAM):
    s = PRES.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = bg
    return s


def kotak(s, x, y, w, h, fill: RGBColor | None = None, line: RGBColor | None = None,
          bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius: float = 0.06, lw: float = 0.9):
    sh = s.shapes.add_shape(bentuk, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(lw)
    if bentuk == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            sh.adjustments[0] = radius
        except (IndexError, ValueError):
            pass
    sh.shadow.inherit = False
    sh.text_frame.word_wrap = True
    return sh


def teks(s, x, y, w, h, isi: str = "", size: float = 14, color: RGBColor = INK,
         bold: bool = False, font: str = FONT, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, line_spacing: float = 1.06, space_after: float = 0,
         italic: bool = False, margin: float = 0.0):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = Inches(0)
    tf.vertical_anchor = anchor
    for i, baris in enumerate(isi.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        if space_after:
            p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = baris
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
        r.font.name = font
    return tb


def paragraf(tf, isi: str, size: float = 14, color: RGBColor = INK, bold: bool = False,
             first: bool = False, space_before: float = 0, space_after: float = 5,
             line_spacing: float = 1.1, italic: bool = False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.line_spacing = line_spacing
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    r = p.add_run()
    r.text = isi
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    r.font.name = FONT
    return p


def butir(s, x, y, w, h, isi: list[str], size: float = 14.5, color: RGBColor = INK,
          jarak: float = 9, bullet: RGBColor = AMBER, line_spacing: float = 1.12,
          tebal_angka: bool = False):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, t in enumerate(isi):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        p.space_after = Pt(jarak)
        pPr = p._pPr if p._pPr is not None else p.get_or_add_pPr()
        pPr.set("marL", str(Emu(Inches(0.3))))
        pPr.set("indent", str(Emu(-Inches(0.3))))
        buClr = etree.SubElement(pPr, qn("a:buClr"))
        clr = etree.SubElement(buClr, qn("a:srgbClr"))
        clr.set("val", "%02X%02X%02X" % (bullet[0], bullet[1], bullet[2]))
        etree.SubElement(pPr, qn("a:buSzPct")).set("val", "90000")
        etree.SubElement(pPr, qn("a:buFont")).set("typeface", "Arial")
        etree.SubElement(pPr, qn("a:buChar")).set("char", "▪")
        r = p.add_run()
        r.text = t
        r.font.size = Pt(size)
        r.font.color.rgb = color
        r.font.name = FONT
        if tebal_angka:
            r.font.bold = False
    return tb


def kicker(s, isi: str, y: float = 0.62, color: RGBColor = AMBER_DARK, x: float = 0.8):
    teks(s, x, y, 9.0, 0.3, isi.upper(), size=10.5, color=color, bold=True)


def judul(s, isi: str, y: float = 0.95, size: float = 31, w: float = 11.6, color: RGBColor = NAVY):
    return teks(s, 0.8, y, w, 1.35, isi, size=size, color=color, bold=True, font=FONT_DISPLAY,
                line_spacing=1.0)


def kaki(s, nomor: int, bg: RGBColor = CREAM):
    warn = MUTED if bg == CREAM else PALE
    ln = s.shapes.add_connector(1, Inches(0.8), Inches(7.0), Inches(12.53), Inches(7.0))
    ln.line.color.rgb = LINE if bg == CREAM else RGBColor(0x33, 0x44, 0x5C)
    ln.line.width = Pt(0.75)
    teks(s, 0.8, 7.08, 7.0, 0.25, "Tim 17 · Taksiran kecepatan kipas dari video · Sprint 1",
         size=8.5, color=warn)
    teks(s, 10.9, 7.08, 1.63, 0.25, f"{nomor:02d}", size=8.5, color=warn, align=PP_ALIGN.RIGHT)


def kartu_angka(s, x, y, w, h, angka: str, label: str, warna: RGBColor = NAVY,
                isi_kartu: RGBColor = WHITE, garis: RGBColor = LINE, ukuran: float = 34,
                label_size: float = 10.5):
    kotak(s, x, y, w, h, fill=isi_kartu, line=garis)
    teks(s, x + 0.22, y + 0.16, w - 0.4, h * 0.55, angka, size=ukuran, color=warna, bold=True,
         line_spacing=1.0)
    teks(s, x + 0.22, y + h - 0.52, w - 0.4, 0.42, label, size=label_size, color=MUTED)


def gambar(s, path: Path, x: float, y: float, w: float | None = None, h: float | None = None):
    with Image.open(path) as im:
        rasio = im.width / im.height
    if w and not h:
        h = w / rasio
    elif h and not w:
        w = h * rasio
    return s.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h)), w, h


def tabel(s, x, y, w, judul_kolom: list[str], baris: list[list[str]],
          lebar: list[float], tinggi_baris: float = 0.42, ukuran: float = 11.5,
          sorot: int | None = None, tinggi_kepala: float = 0.46, rata: list[str] | None = None):
    baris_total = len(baris) + 1
    shp = s.shapes.add_table(baris_total, len(judul_kolom), Inches(x), Inches(y),
                             Inches(w), Inches(tinggi_kepala + tinggi_baris * len(baris)))
    tbl = shp.table
    tbl.first_row = True
    tbl.horz_banding = False
    for i, lebar_sel in enumerate(lebar):
        tbl.columns[i].width = Inches(lebar_sel)
    tbl.rows[0].height = Inches(tinggi_kepala)
    for i in range(1, baris_total):
        tbl.rows[i].height = Inches(tinggi_baris)
    for j, judul_sel in enumerate(judul_kolom):
        sel = tbl.cell(0, j)
        sel.fill.solid()
        sel.fill.fore_color.rgb = NAVY
        sel.margin_left = Inches(0.12)
        sel.margin_right = Inches(0.08)
        sel.margin_top = sel.margin_bottom = Inches(0.03)
        sel.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = sel.text_frame.paragraphs[0]
        kiri = rata[j] == "l" if rata else j == 0
        p.alignment = PP_ALIGN.LEFT if kiri else PP_ALIGN.CENTER
        r = p.add_run(); r.text = judul_sel
        r.font.size = Pt(10.5); r.font.bold = True; r.font.color.rgb = WHITE; r.font.name = FONT
    for i, isi_baris in enumerate(baris, start=1):
        for j, nilai in enumerate(isi_baris):
            sel = tbl.cell(i, j)
            sel.fill.solid()
            sorotan = sorot is not None and i == sorot
            sel.fill.fore_color.rgb = AMBER_SOFT if sorotan else (WHITE if i % 2 else RGBColor(0xF3, 0xF4, 0xF7))
            sel.margin_left = Inches(0.12)
            sel.margin_right = Inches(0.08)
            sel.margin_top = sel.margin_bottom = Inches(0.02)
            sel.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = sel.text_frame.paragraphs[0]
            kiri = rata[j] == "l" if rata else j == 0
            p.alignment = PP_ALIGN.LEFT if kiri else PP_ALIGN.CENTER
            r = p.add_run(); r.text = nilai
            r.font.size = Pt(ukuran)
            r.font.name = FONT
            r.font.bold = sorotan
            r.font.color.rgb = INK
    return shp


# ================================================================== 1. COVER
s = tambah(NAVY)
kotak(s, 0, 0, 13.333, 0.14, fill=AMBER, bentuk=MSO_SHAPE.RECTANGLE)
teks(s, 0.85, 0.85, 9.0, 0.3, "CAPSTONE DEEP LEARNING 2026  ·  SAINS DATA ITERA  ·  TIM 17",
     size=11, color=RGBColor(0xE7, 0xC9, 0x9C), bold=True)
kotak(s, 0.85, 1.62, 1.15, 0.06, fill=AMBER, bentuk=MSO_SHAPE.RECTANGLE)
judul(s, "Menaksir Kecepatan\nKipas dari Video", y=1.95, size=46, w=10.6, color=WHITE)
teks(s, 0.85, 4.12, 10.4, 0.4,
     "Demo Sprint 1 — empat pembicara, empat jalur model, satu protokol yang dibekukan.",
     size=15.5, color=RGBColor(0xD5, 0xDC, 0xE6), italic=True)
garis = s.shapes.add_connector(1, Inches(0.85), Inches(4.75), Inches(12.5), Inches(4.75))
garis.line.color.rgb = RGBColor(0x3A, 0x4C, 0x66)
garis.line.width = Pt(0.9)
for i, (nama, nim, jalur) in enumerate([
    ("Fiodora Alysa Juandi", "123450051", "CNN"),
    ("Mia al Musdari", "123450068", "Autoencoder"),
    ("Haikal Fransisko Simbolon", "123450106", "RNN"),
    ("Ginda Fajar Riadi Marpaung", "123450103", "Transfer learning"),
]):
    kol = i % 2
    bar = i // 2
    x = 0.85 + kol * 5.9
    y = 5.02 + bar * 0.72
    teks(s, x, y, 5.6, 0.28, nama, size=13, color=WHITE, bold=True)
    teks(s, x, y + 0.28, 5.6, 0.24, f"{nim}  ·  {jalur}", size=10.5, color=RGBColor(0x9F, 0xAD, 0xBF))
teks(s, 0.85, 6.85, 6.0, 0.26, "Pembimbing: Ade Lailani", size=10,
     color=RGBColor(0x9F, 0xAD, 0xBF))
teks(s, 9.6, 6.85, 2.95, 0.26, "Sesi data 20 Nov 2026 · demo Desember 2026", size=10,
     color=RGBColor(0x9F, 0xAD, 0xBF), align=PP_ALIGN.RIGHT)

# ================================================================== 2. KASUS
s = tambah()
kicker(s, "Kasus")
judul(s, "Satu kamera di atas meja,\nsatu angka yang harus ditaksir")
butir(s, 0.8, 2.72, 6.6, 3.4, [
    "Target: duty PWM kipas 0–100 % (nilai 0–255 pada aktuator).",
    "Masukan: klip 10 bingkai, 10 fps, potongan ROI kipas 64 × 64.",
    "Rancangan: 9 taraf duty × 2 taraf lampu × 20 ulangan = 360 kondisi, urutan acak.",
    "Pertanyaan: seberapa jauh kecepatan kipas bisa dibaca dari gambar saja?",
], size=15)
kotak(s, 7.95, 2.55, 4.55, 2.75, fill=WHITE, line=LINE)
teks(s, 8.2, 2.72, 4.1, 0.3, "MENGAPA INI LAYAK DIKERJAKAN", size=9.5, color=AMBER_DARK, bold=True)
teks(s, 8.2, 3.05, 4.05, 1.3,
     "Tanpa sensor putaran, kipas hanya dikendalikan lewat PWM. Kalau kamera bisa menaksir duty, "
     "kamera murah bisa menggantikan tachometer.", size=13, color=INK, italic=True, line_spacing=1.1)
teks(s, 8.2, 4.55, 4.05, 0.6, "Tugasnya regresi satu nilai — bukan klasifikasi, bukan deteksi objek.",
     size=10.5, color=MUTED, line_spacing=1.1)
kartu_angka(s, 0.8, 5.55, 2.75, 1.15, "360", "kondisi teracak")
kartu_angka(s, 3.75, 5.55, 2.75, 1.15, "9", "taraf duty (0–255)")
kartu_angka(s, 6.7, 5.55, 2.75, 1.15, "20", "ulangan tiap kondisi")
kaki(s, 2)

# ================================================================== 3. DATA
s = tambah()
kicker(s, "Data")
judul(s, "Satu sesi, 33 menit, 360 kondisi,\nnol kondisi hilang")
kartu_angka(s, 0.8, 2.55, 2.75, 1.28, "360", "kondisi (9 duty × 2 lampu × 20)", ukuran=30)
kartu_angka(s, 3.75, 2.55, 2.75, 1.28, "19.810", "bingkai kamera 10 fps", ukuran=30)
kartu_angka(s, 6.7, 2.55, 2.75, 1.28, "1.063", "klip 10 bingkai", ukuran=30)
kartu_angka(s, 9.65, 2.55, 2.85, 1.28, "633 / 216 / 214", "latih / validasi / uji", ukuran=21)
butir(s, 0.8, 4.15, 6.0, 2.5, [
    "Sesi 20 Nov 2026, 09.55–10.28, kamera 640 × 480 pada 10 fps.",
    "Selang bingkai median 0,100 s (maksimum 0,14 s); 48–51 bingkai per kondisi.",
    "Wi-Fi ESP32 putus tiga kali dan tersambung lagi dalam ± 5 detik.",
], size=14.5)
kotak(s, 7.15, 4.2, 5.35, 2.35, fill=BLUE_SOFT, line=None)
teks(s, 7.4, 4.38, 4.85, 0.3, "YANG DISIMPAN BERSAMA DATA", size=9.5, color=NAVY, bold=True)
teks(s, 7.4, 4.72, 4.9, 1.6,
     "19.816 berkas dalam MANIFEST.json, SHA-256 per berkas, plus sidik data "
     "ac4b9ac3fc7d10f3063967af0dcc35b4. Semua anggota memakai isi data yang sama persis.",
     size=12.5, color=INK, line_spacing=1.15)
kaki(s, 3)

# ================================================================== 4. GRID
s = tambah()
kicker(s, "Data · apa yang dilihat model")
judul(s, "Sembilan taraf duty,\nsatu bingkai wakil tiap taraf")
gambar(s, GAMBAR / "fig_bingkai.png", 7.15, 1.95, h=4.72)
butir(s, 0.8, 2.05, 5.7, 3.5, [
    "Duty 0: bilah tajam, kipas benar-benar diam.",
    "Duty 32 ke atas: bilah sudah kabur merata — yang tersisa hanya cakram abu-abu.",
    "Duty 224 dan 255 hampir kembar di mata kamera 10 fps.",
    "Karena itu energi beda-bingkai turun saat putaran naik, bukan sebaliknya.",
], size=14.5, jarak=11)
kotak(s, 0.8, 5.55, 5.7, 0.95, fill=AMBER_SOFT, line=None)
teks(s, 1.02, 5.68, 5.3, 0.7, "Konsekuensi: dua taraf tertinggi sulit dibedakan, dan semua model "
     "akan menebak di sekitar 85 % untuk keduanya.", size=11.5, color=RGBColor(0x6B, 0x45, 0x12))
kaki(s, 4)

# ================================================================== 5. MUTU
s = tambah()
kicker(s, "Mutu data")
judul(s, "Batasnya ada di rekaman,\nbukan hanya di model")
gambar(s, GAMBAR / "fig_energi.png", 0.66, 2.28, w=7.0)
for i, (nomor, isi) in enumerate([
    ("1", "Arus kipas naik sebanding duty: 0 → 246,8 mA. Label duty sah."),
    ("2", "Energi beda-bingkai turun 16,3 (duty 32) → 4,3 (duty 224): cepat berarti kabur."),
    ("3", "95 klip duty 0 masih berputar sisa (energi 40,0 vs 1,3 saat diam)."),
]):
    y = 2.35 + i * 1.28
    teks(s, 7.95, y, 0.4, 0.4, nomor, size=15, color=AMBER, bold=True)
    teks(s, 8.4, y - 0.03, 4.2, 1.2, isi, size=12.5, color=INK, line_spacing=1.12)
kotak(s, 7.95, 6.15, 4.6, 0.62, fill=WHITE, line=LINE)
teks(s, 8.12, 6.26, 4.3, 0.45, "Dua detik pertama dibuang: di sana semua duty masih mirip.",
     size=10.5, color=MUTED)
kaki(s, 5)

# ================================================================== 6. PROTOKOL
s = tambah()
kicker(s, "Protokol")
judul(s, "Agar empat jalur dibandingkan\ndengan adil")
tabel(s, 0.8, 2.5, 7.85,
      ["Butir", "Aturan yang dibekukan"],
      [
          ["Masukan", "Klip 10 bingkai di detik 2–5; ROI 64 × 64; RGB"],
          ["Pemisahan", "Per ulangan, seed 2026 — bukan acak per klip"],
          ["Ukuran", "633 latih · 216 validasi · 214 uji"],
          ["Metrik", "MAE (% duty), didampingi RMSE dan R²"],
          ["Anggaran", "≤ 20 menit CPU per jalur per seed"],
          ["Data uji", "Sekali saja, di sprint terakhir"],
      ],
      lebar=[1.85, 6.0], tinggi_baris=0.44, ukuran=11.5, rata=["l", "l"])
kotak(s, 9.05, 2.5, 3.45, 3.35, fill=NAVY, line=None)
teks(s, 9.3, 2.72, 3.0, 0.3, "STATUS", size=9.5, color=RGBColor(0xE7, 0xC9, 0x9C), bold=True)
teks(s, 9.3, 3.05, 2.95, 2.5,
     "Dibekukan setelah Sprint 0 dan disetujui pembimbing. Setelah itu hanya boleh berubah lewat "
     "pull request yang disetujui.", size=12, color=WHITE, line_spacing=1.15)
teks(s, 9.3, 5.35, 2.95, 0.3, "data_hash", size=9, color=PALE)
teks(s, 9.3, 5.6, 2.95, 0.3, "ac4b9ac3fc7d10f3063967af0dcc35b4", size=9.5, color=WHITE, bold=True)
teks(s, 0.8, 5.95, 7.9, 0.8, "Pembanding nol: penebak rata-rata latih (MAE 27,9). Baseline ridge starter "
     "tidak dijalankan karena 122.880 fitur per klip tidak muat memori laptop.",
     size=10.5, color=MUTED, line_spacing=1.12)
kaki(s, 6)

# ================================================================== 7. PIPELINE
s = tambah()
kicker(s, "Cara kerja")
judul(s, "Dari bingkai kamera ke satu angka duty")
langkah = [
    ("Bingkai", "640 × 480, 10 fps"),
    ("Potong ROI", "kipas saja, RGB 64 × 64"),
    ("Tumpuk 10 bingkai", "menjadi tensor 30 × 64 × 64"),
    ("Model", "CNN · RNN · AE · TL"),
    ("Taksiran", "duty % (0–100)"),
]
x = 0.8
for i, (judul_l, sub) in enumerate(langkah):
    kotak(s, x, 2.55, 1.98, 1.5, fill=WHITE, line=LINE)
    teks(s, x + 0.16, 2.7, 1.66, 0.4, judul_l, size=12, color=NAVY, bold=True, line_spacing=1.05)
    teks(s, x + 0.16, 3.25, 1.66, 0.62, sub, size=9.5, color=MUTED, line_spacing=1.08)
    if i < 4:
        teks(s, x + 2.0, 3.05, 0.28, 0.4, "›", size=22, color=AMBER, bold=True, align=PP_ALIGN.CENTER)
    x += 2.28
teks(s, 0.8, 4.35, 11.6, 0.3, "PEMISAHAN BERBASIS ULANGAN — TIGA KLIP SATU KONDISI TIDAK PERNAH TERBELAH",
     size=9.5, color=AMBER_DARK, bold=True)
porsi = [("Latih", "12 ulangan", 633, 6.72, NAVY),
         ("Validasi", "4 ulangan", 216, 2.29, RGBColor(0x3E, 0x5C, 0x8C)),
         ("Uji", "4 ulangan", 214, 2.27, RGBColor(0x8C, 0x9B, 0xB3))]
x = 0.8
for nama, ket, n, w, warna in porsi:
    kotak(s, x, 4.72, w, 1.0, fill=warna, bentuk=MSO_SHAPE.RECTANGLE)
    teks(s, x + 0.2, 4.84, w - 0.4, 0.32, f"{nama} · {n} klip", size=12.5, color=WHITE, bold=True)
    teks(s, x + 0.2, 5.2, w - 0.4, 0.3, ket, size=9.5, color=RGBColor(0xD8, 0xDF, 0xE8))
    x += w + 0.18
teks(s, 0.8, 5.95, 11.6, 0.6, "Normalisasi per kanal dihitung hanya dari data latih. Data uji tidak "
     "disentuh sampai sprint terakhir — itu janji protokol, bukan sekadar niat.",
     size=11.5, color=MUTED, italic=True)
kaki(s, 7)


# ================================================================== 8-11. MODEL
def slide_model(nomor: int, jalur: str, judul_isi: str, mae: str, rmse: str, r2: str,
                param: str, durasi: str, latensi: str, butir_isi: list[str],
                catatan: str, aksen: RGBColor = NAVY, isi_kartu: RGBColor = BLUE_SOFT):
    s = tambah()
    kicker(s, jalur)
    judul(s, judul_isi)
    butir(s, 0.8, 2.5, 6.55, 3.6, butir_isi, size=13.5, jarak=10)
    # hero
    kotak(s, 7.55, 2.35, 5.0, 2.62, fill=isi_kartu, line=None)
    teks(s, 7.85, 2.5, 4.4, 0.3, "MAE VALIDASI", size=9.5, color=AKSEN_MUTED(aksen), bold=True)
    teks(s, 7.8, 2.78, 2.6, 1.2, mae, size=62, color=aksen, bold=True, line_spacing=0.95)
    teks(s, 10.05, 2.95, 2.3, 0.9, "persen duty", size=13, color=MUTED, line_spacing=1.05)
    teks(s, 7.88, 4.28, 4.3, 0.45, f"RMSE {rmse}  ·  R² {r2}", size=12.5, color=INK)
    for i, (lab, val) in enumerate([("Parameter", param), ("Latih", durasi),
                                    ("Latensi", latensi), ("Seed", "1")]):
        x = 7.55 + i * 1.26
        teks(s, x + 0.06, 5.2, 1.2, 0.28, lab.upper(), size=8, color=MUTED)
        teks(s, x + 0.06, 5.46, 1.22, 0.3, val, size=11.5, color=NAVY, bold=True)
    kotak(s, 7.55, 6.05, 5.0, 0.72, fill=WHITE, line=LINE)
    teks(s, 7.72, 6.15, 4.7, 0.55, catatan, size=10, color=MUTED, line_spacing=1.08)
    kaki(s, nomor)
    return s


def AKSEN_MUTED(warna: RGBColor) -> RGBColor:
    return RGBColor(int(warna[0] * 0.75 + 60), int(warna[1] * 0.75 + 55), int(warna[2] * 0.75 + 45))


slide_model(
    8, "Jalur 1 · CNN — Fiodora Alysa Juandi (123450051)",
    "Sepuluh bingkai ditumpuk,\nlalu dikonvolusi",
    "14,4", "20,6", "0,59", "249.089", "50 s", "0,8 ms",
    [
        "10 bingkai ditumpuk sebagai kanal (30 kanal), CNN kecil, 25 epoch, AdamW lr 2·10⁻³.",
        "Terbaik di duty rendah: MAE 9,5 pada duty 32.",
        "Terlemah di duty 255: MAE 32,4 — taksirannya 67,6 untuk target 100.",
        "Paling murah: 0,8 ms per klip — 48 kali lebih cepat daripada TL.",
    ],
    "Batasnya bukan kapasitas jaringan: informasi putaran tidak ada di bingkai yang kabur.",
)

slide_model(
    9, "Jalur 2 · Autoencoder — Mia al Musdari (123450068)",
    "Penyandi yang belajar\nmerekonstruksi bingkai",
    "24,8", "29,8", "0,15", "48.001", "52 s", "0,3 ms",
    [
        "Autoencoder konvolusi merekonstruksi klip 30 × 64 × 64 (25 epoch); encoder dibekukan.",
        "Kepala regresi dari laten 32 dimensi dilatih 30 epoch.",
        "Taksiran hampir datar di sekitar 50 % untuk duty 96–255.",
        "Praktis setara penebak rata-rata (27,9) dengan 48 ribu parameter.",
    ],
    "Laten menyimpan bentuk kipas yang sama di semua klip — tingkat kabur tidak tersimpan.",
    aksen=RGBColor(0x5B, 0x66, 0x78),
)

slide_model(
    10, "Jalur 3 · RNN (CNN–LSTM) — Haikal Fransisko Simbolon (123450106)",
    "Bingkai dibaca berurutan,\nlalu diringkas LSTM",
    "14,4", "21,0", "0,58", "57.041", "173 s", "2,3 ms",
    [
        "CNN per bingkai dengan bobot bersama → 10 langkah → LSTM 64 unit → satu duty.",
        "Setara CNN (14,4) dengan seperempat parameter, tetapi tiga kali lebih lama.",
        "Urutan tidak menolong: pada duty tinggi bingkai berurutan hampir identik.",
        "Galat duty 255 masih 27,9 — gerak hanya terbaca di duty rendah.",
    ],
    "Sebelum arsitektur temporal yang lebih rumit, fps atau pajanan kamera harus dinaikkan.",
)

slide_model(
    11, "Jalur 4 · Transfer learning — Ginda Fajar Riadi Marpaung (123450103)",
    "Fitur ImageNet, adaptor kecil,\nsatu kepala regresi",
    "12,4", "20,2", "0,61", "1.518.974", "316 s", "38,5 ms",
    [
        "MobileNetV3-Small pralatih ImageNet; adaptor 1 × 1 yang dipelajari memadatkan 10 bingkai jadi 3 kanal.",
        "AdamW lr 5·10⁻⁴, 10 epoch, epoch terbaik ke-7; gambar 128 px.",
        "Terbaik di tim: MAE 12,4 (11,3 bila klip putaran sisa dikeluarkan).",
        "Termahal: 1,5 juta parameter dan 38,5 ms — 48 kali latensi CNN.",
    ],
    "Yang dipelajari model adalah 'seberapa kabur' bilah — sinyal yang berkorelasi dengan duty.",
    aksen=RGBColor(0xB5, 0x6A, 0x14), isi_kartu=AMBER_SOFT,
)

# ================================================================== 12. NON-DL
s = tambah()
kicker(s, "Pembanding non-deep-learning")
judul(s, "Energi beda-bingkai:\npembanding yang jujur")
butir(s, 0.8, 2.5, 6.6, 3.4, [
    "Fitur: rata-rata |bingkai t − bingkai t−1| per klip, lalu regresi linear.",
    "Rencana awal (energi saja): MAE 25,3. Dengan log energi, simpangan temporal, dan tekstur: 19,3.",
    "Koefisien energinya negatif — sesuai temuan mutu data: makin cepat, makin kabur.",
    "Tanpa GPU, 0,4 detik, empat koefisien — dan masih mengalahkan Autoencoder.",
], size=14)
kotak(s, 7.85, 2.45, 4.7, 1.85, fill=WHITE, line=LINE)
teks(s, 8.1, 2.62, 4.2, 0.3, "MAE VALIDASI", size=9.5, color=MUTED, bold=True)
teks(s, 8.1, 2.88, 2.2, 1.0, "19,3", size=54, color=RGBColor(0x3E, 0x5C, 0x8C), bold=True, line_spacing=0.95)
teks(s, 10.0, 3.35, 2.3, 0.7, "persen duty\n(energi saja: 25,3)", size=10.5, color=MUTED, line_spacing=1.1)
kotak(s, 7.85, 4.45, 4.7, 1.75, fill=NAVY, line=None)
teks(s, 8.1, 4.6, 4.2, 1.5, "Pelajaran: model termahal tidak otomatis terbaik. Pembanding murah wajib "
     "ada supaya kenaikan MAE bisa dikaitkan dengan arsitektur, bukan sekadar dengan usaha.",
     size=12, color=WHITE, line_spacing=1.14)
kaki(s, 12)

# ================================================================== 13. KOMPARASI
s = tambah()
kicker(s, "Hasil")
judul(s, "Transfer learning menang tipis,\nCNN menang jauh di biaya")
tabel(s, 0.8, 2.35, 11.75,
      ["Jalur", "MAE", "RMSE", "R²", "Parameter", "Latensi", "Latih"],
      [
          ["TL · MobileNetV3-Small", "12,4", "20,2", "0,61", "1.518.974", "38,5 ms", "316 s"],
          ["CNN · 10 bingkai ditumpuk", "14,4", "20,6", "0,59", "249.089", "0,8 ms", "50 s"],
          ["RNN · CNN–LSTM", "14,4", "21,0", "0,58", "57.041", "2,3 ms", "173 s"],
          ["Non-DL · energi + 3 fitur", "19,3", "24,7", "0,42", "4 koefisien", "—", "< 1 s"],
          ["AE · penyandi dibekukan", "24,8", "29,8", "0,15", "48.001", "0,3 ms", "52 s"],
          ["Penebak rata-rata latih", "27,9", "—", "—", "—", "—", "—"],
      ],
      lebar=[4.15, 1.15, 1.2, 1.0, 2.1, 1.3, 1.15],
      tinggi_baris=0.46, ukuran=11.5, sorot=1)
teks(s, 0.8, 5.85, 7.6, 0.9,
     "TL unggul 2 poin duty dari CNN, tetapi 6× parameter, 6× waktu latih, dan 48× latensi inferensi. "
     "Selisihnya kecil dibanding biayanya — keputusan untuk laptop meja harus mempertimbangkan itu.",
     size=11.5, color=MUTED, line_spacing=1.15)
kotak(s, 8.85, 5.8, 3.7, 0.95, fill=AMBER_SOFT, line=None)
teks(s, 9.05, 5.92, 3.35, 0.75, "Semua jalur DL mengalahkan penebak rata-rata. Tidak ada yang di bawah 10 % duty.",
     size=10.5, color=RGBColor(0x6B, 0x45, 0x12), line_spacing=1.1)
kaki(s, 13)

# ================================================================== 14. PER DUTY
s = tambah()
kicker(s, "Hasil · di mana galatnya")
judul(s, "Dua taraf tertinggi adalah\ntitik terlemah semua model")
gambar(s, GAMBAR / "fig_mae_duty.png", 0.62, 2.2, w=7.65)
kotak(s, 8.5, 2.32, 4.1, 1.35, fill=WHITE, line=LINE)
teks(s, 8.7, 2.45, 3.7, 0.28, "TL PADA DUTY 224 DAN 255", size=8.5, color=MUTED, bold=True)
teks(s, 8.7, 2.72, 3.7, 0.8, "Taksiran 84,8 % untuk keduanya — target 88 % dan 100 %.", size=11,
     color=INK, line_spacing=1.1)
kotak(s, 8.5, 3.85, 4.1, 1.35, fill=WHITE, line=LINE)
teks(s, 8.7, 3.98, 3.7, 0.28, "PENEBAK RATA-RATA MENANG DI DUTY 128", size=8.5, color=MUTED, bold=True)
teks(s, 8.7, 4.25, 3.7, 0.8, "Karena 50 % adalah rata-ratanya. Itu sebabnya metrik utama MAE keseluruhan.",
     size=11, color=INK, line_spacing=1.1)
kotak(s, 8.5, 5.38, 4.1, 1.3, fill=NAVY, line=None)
teks(s, 8.7, 5.52, 3.7, 1.0, "Model terbaik pun menyamakan dua taraf tertinggi. Ini batas rekaman, bukan batas model.",
     size=11, color=WHITE, line_spacing=1.12)
kaki(s, 14)

# ================================================================== 15. INTEGRASI
s = tambah()
kicker(s, "Reproduksibilitas")
judul(s, "Satu perintah, empat tes,\nsatu sidik data")
kotak(s, 0.8, 2.4, 3.75, 3.65, fill=WHITE, line=LINE)
teks(s, 1.02, 2.58, 3.3, 0.3, "SATU PERINTAH", size=9.5, color=AMBER_DARK, bold=True)
teks(s, 1.02, 2.9, 3.3, 0.4, "python run_all.py", size=14, color=NAVY, bold=True)
teks(s, 1.02, 3.42, 3.3, 1.0, "--seeds 1 2 3\n--hanya contoh-tl\n--final      # uji, sekali",
     size=9, color=MUTED, font="Consolas", line_spacing=1.25)
teks(s, 1.02, 4.5, 3.3, 1.4,
     "Menjalankan setiap model lalu merakit tabel komparasi dari metrics.json. Tidak ada angka "
     "yang diketik manual.", size=10, color=MUTED, line_spacing=1.12)
kotak(s, 4.78, 2.4, 3.75, 3.65, fill=WHITE, line=LINE)
teks(s, 5.0, 2.58, 3.3, 0.3, "EMPAT TES", size=9.5, color=AMBER_DARK, bold=True)
teks(s, 5.0, 2.9, 3.3, 0.45, "4 passed", size=22, color=NAVY, bold=True)
teks(s, 5.0, 3.48, 3.4, 1.5,
     "persen duty · metrik per taraf\npemisahan per ulangan\ntarget acak kalah dari rata-rata",
     size=9.5, color=MUTED, line_spacing=1.35)
teks(s, 5.0, 4.92, 3.3, 1.0, "Tes terakhir memastikan MAE bukan kebetulan: target dirusak, model harus kalah.",
     size=10, color=MUTED, line_spacing=1.12)
kotak(s, 8.76, 2.4, 3.85, 3.65, fill=WHITE, line=LINE)
teks(s, 8.98, 2.58, 3.4, 0.3, "SATU SIDIK DATA", size=9.5, color=AMBER_DARK, bold=True)
teks(s, 8.98, 2.9, 3.4, 0.5, "ac4b9ac3…35b4", size=13, color=NAVY, bold=True)
teks(s, 8.98, 3.42, 3.4, 0.6, "19.816 berkas · SHA-256 per berkas", size=9.5, color=MUTED)
teks(s, 8.98, 4.1, 3.4, 1.8,
     "data_hash di metrics.json harus sama dengan hitungan dari data/MANIFEST.json — artefak yang "
     "tidak cocok ditolak saat diperiksa.", size=10, color=MUTED, line_spacing=1.12)
teks(s, 0.8, 6.5, 11.8, 0.35, "Semua jalur: python models/contoh-<jalur>/run.py --seed 1  ·  "
     "evaluasi resmi lewat src.common.evaluate yang tidak diubah.", size=10, color=MUTED)
kaki(s, 15)

# ================================================================== 16. BATAS
s = tambah()
kicker(s, "Penutup · batas dan lanjutan")
judul(s, "Apa yang belum selesai,\ndan apa yang kami ubah")
kotak(s, 0.8, 2.4, 5.75, 2.6, fill=WHITE, line=LINE)
teks(s, 1.05, 2.58, 5.2, 0.3, "BATAS YANG KAMI AKUI", size=9.5, color=AMBER_DARK, bold=True)
butir(s, 1.05, 2.95, 5.2, 1.9, [
    "Angka masih seed 1 pada data validasi; data uji belum disentuh.",
    "Belum ada rerata ± simpangan baku antar-seed.",
    "Ablasi baru dijadwalkan, belum dijalankan.",
    "TL butuh 38,5 ms per klip; belum diuji di perangkat lain.",
], size=11.5, jarak=6, bullet=AMBER_DARK)
kotak(s, 6.75, 2.4, 5.75, 2.6, fill=NAVY, line=None)
teks(s, 7.0, 2.58, 5.2, 0.3, "RENCANA SPRINT 2", size=9.5, color=RGBColor(0xE7, 0xC9, 0x9C), bold=True)
butir(s, 7.0, 2.95, 5.2, 1.9, [
    "Kondisi lebih panjang atau jeda berhenti sebelum duty 0.",
    "fps atau pajanan lebih pendek supaya bilah tidak kabur.",
    "Tiga seed, dua ablasi per jalur, uji sekali di akhir.",
    "Klasifikasi sembilan taraf sebagai pembanding regresi.",
], size=11.5, jarak=6, bullet=RGBColor(0xE7, 0xC9, 0x9C), color=WHITE)
teks(s, 0.8, 5.32, 11.7, 1.2, "Dua batas terbesar kami tidak datang dari arsitektur, melainkan dari rekaman: "
     "bilah yang kabur pada duty tinggi dan kipas yang belum berhenti pada kondisi duty 0. "
     "Karena itu Sprint 2 dimulai dari cara merekam, bukan dari model yang lebih besar.",
     size=12.5, color=INK, line_spacing=1.18)
kaki(s, 16)

# ================================================================== 17. TERIMA KASIH
s = tambah(NAVY)
kotak(s, 0, 0, 13.333, 0.14, fill=AMBER, bentuk=MSO_SHAPE.RECTANGLE)
teks(s, 0.85, 1.35, 6.0, 0.3, "TIM 17 · CAPSTONE DEEP LEARNING 2026", size=11,
     color=RGBColor(0xE7, 0xC9, 0x9C), bold=True)
judul(s, "Terima kasih", y=1.85, size=54, color=WHITE)
teks(s, 0.85, 3.15, 9.5, 0.5, "Pertanyaan, sanggahan, dan saran sangat kami harapkan.",
     size=16, color=RGBColor(0xD5, 0xDC, 0xE6), italic=True)
kotak(s, 0.85, 4.35, 1.15, 0.06, fill=AMBER, bentuk=MSO_SHAPE.RECTANGLE)
for i, (nama, nim, jalur) in enumerate([
    ("Fiodora Alysa Juandi", "123450051", "CNN"),
    ("Mia al Musdari", "123450068", "Autoencoder"),
    ("Haikal Fransisko Simbolon", "123450106", "RNN"),
    ("Ginda Fajar Riadi Marpaung", "123450103", "Transfer learning"),
]):
    kol, bar = i % 2, i // 2
    x = 0.85 + kol * 5.9
    y = 4.65 + bar * 0.78
    teks(s, x, y, 5.6, 0.3, nama, size=13, color=WHITE, bold=True)
    teks(s, x, y + 0.3, 5.6, 0.25, f"{nim} · {jalur}", size=10.5, color=RGBColor(0x9F, 0xAD, 0xBF))
teks(s, 0.85, 6.72, 8.0, 0.3, "Dokumen angka: reports/hasil_komparasi.md · Bukti: sprint/sprint-1",
     size=9.5, color=RGBColor(0x9F, 0xAD, 0xBF))

CATATAN = [
    "Sapa singkat, sebut nama tim dan kasus. Jangan membaca slide — biarkan judul yang berbicara.",
    "Satu kalimat kunci: kami menaksir angka duty, bukan mengklasifikasi gambar. Sebut 360 kondisi.",
    "Tekankan: satu sesi, tanpa kondisi hilang, meski Wi-Fi ESP32 putus tiga kali.",
    "Tunjuk grid: duty 0 tajam, 32 ke atas kabur merata, 224 dan 255 hampir kembar. Ini batas rekaman.",
    "Tiga temuan mutu: label sah (arus naik), blur naik bersama putaran (energi turun), 95 klip sisa putar.",
    "Protokol dibekukan. Sebut 633/216/214, MAE, dan data uji hanya sekali di sprint terakhir.",
    "Alur lima langkah. Tekankan split per ulangan agar tiga klip satu kondisi tidak terbelah.",
    "CNN: 14,4. Bagus di duty rendah, lemah di 255. Paling murah: 0,8 ms.",
    "AE: 24,8 — hampir setara penebak rata-rata. Jelaskan sebabnya: laten menyimpan bentuk, bukan kabur.",
    "RNN: 14,4, setara CNN dengan seperempat parameter tapi tiga kali lebih lama. Urutan tidak menolong.",
    "TL: 12,4, terbaik. Sebut adaptor 1×1 dan biayanya: 38,5 ms, 48 kali CNN.",
    "Non-DL: 19,3, mengalahkan AE. Ini bukti bahwa pembanding murah wajib ada.",
    "Komparasi: TL unggul 2 poin duty, tetapi 6× parameter dan 48× latensi. Ajak berpikir soal biaya.",
    "Dua taraf tertinggi titik terlemah. Penebak rata-rata menang di duty 128 — karena 50 % rata-ratanya.",
    "Reproduksibilitas: run_all, empat tes lulus, satu hash data. Artefak yang tidak cocok ditolak.",
    "Jujur soal batas: seed 1, uji belum disentuh, ablasi belum jalan. Arah Sprint 2 dimulai dari cara merekam.",
    "Terima kasih. Buka sesi tanya jawab; pengganti menjawab sesuai Lampiran C naskah.",
]
for slide, catatan_slide in zip(PRES.slides, CATATAN):
    slide.notes_slide.notes_text_frame.text = catatan_slide

PRES.core_properties.title = "Demo Sprint 1 — Tim 17: Taksiran Kecepatan Kipas dari Video"
PRES.core_properties.author = "Tim 17 — Capstone Deep Learning 2026"
PRES.core_properties.subject = "Naskah visual demo Sprint 1"
PRES.core_properties.language = "id-ID"

OUT.parent.mkdir(parents=True, exist_ok=True)
PRES.save(OUT)
print("tersimpan:", OUT, "| slide:", len(PRES.slides))
