"""Membuat gambar pendukung demo Sprint 1 Tim 17 (bingkai contoh + grafik)."""
from __future__ import annotations

import bisect
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

AKAR = Path(r"C:\Users\ginda fajar\workbench-workspace\deep-learning\Capstone-Deep-Learning-Tim-17")
SESI = AKAR / "data" / "sesi-20261120-095538"
OUT = AKAR / "scratch" / "gambar"
OUT.mkdir(parents=True, exist_ok=True)

POTONG = (0.1, 0.15, 0.78, 1.0)
BIRU = "#1f3b73"
ORANYE = "#e08b2d"
ABU = "#8a94a6"

# ---------------------------------------------------------------- bingkai contoh
with (SESI / "label.csv").open(encoding="utf-8") as f:
    baris = list(csv.DictReader(f))
for b in baris:
    b["kipas"] = int(b["kipas"])
    b["lampu"] = int(b["lampu"])
    b["t_mulai_host"] = float(b["t_mulai_host"])
    b["t_selesai_host"] = float(b["t_selesai_host"])
    b["ulangan"] = int(b["ulangan"])
baris.sort(key=lambda b: b["t_mulai_host"])
for i, b in enumerate(baris):
    b["sebelum"] = baris[i - 1]["kipas"] if i else -1

with (SESI / "kamera_index.csv").open(encoding="utf-8") as f:
    kam = [(r["berkas"], float(r["t_host"])) for r in csv.DictReader(f)]
kam.sort(key=lambda r: r[1])
waktu = [r[1] for r in kam]


def berkas_pada(t: float) -> str:
    i = bisect.bisect_left(waktu, t)
    return kam[min(i, len(kam) - 1)][0]


def potong(nama: str, ukuran: int, rgb: bool = True) -> Image.Image:
    with Image.open(SESI / "kamera" / nama) as im:
        im = im.convert("RGB" if rgb else "L")
        w, h = im.size
        x1, y1, x2, y2 = POTONG
        return im.crop((int(x1 * w), int(y1 * h), int(x2 * w), int(y2 * h))).resize((ukuran, ukuran), Image.LANCZOS)


pilihan_duty = [0, 32, 64, 96, 128, 160, 192, 224, 255]


def energi(b: dict) -> float:
    """Energi beda-bingkai (abu-abu 64x64) pada detik 3-5 satu kondisi."""
    t0 = b["t_mulai_host"] + 3.5
    nama = [berkas_pada(t0 + k * 0.1) for k in range(4)]
    abu = [np.asarray(potong(n, 64, rgb=False), dtype=np.float32) / 255.0 for n in nama]
    return float(np.mean([np.abs(abu[i + 1] - abu[i]).mean() for i in range(3)])) * 1000


def wakil(duty: int) -> dict:
    """Kondisi dengan energi beda-bingkai paling dekat median untuk taraf itu."""
    calon = [b for b in baris if b["kipas"] == duty]
    langkah = max(1, len(calon) // 8)
    sampel = calon[::langkah][:8]
    skor = [(energi(b), b) for b in sampel]
    skor.sort(key=lambda s: s[0])
    return skor[len(skor) // 2][1]


fig, axes = plt.subplots(3, 3, figsize=(7.4, 7.6), dpi=200)
for ax, duty in zip(axes.ravel(), pilihan_duty):
    b = wakil(duty)
    nama = berkas_pada(b["t_mulai_host"] + 4.0)
    ax.imshow(potong(nama, 320))
    ax.set_title(f"duty {duty}  ({duty/255*100:.0f} %)".replace(".", ","),
                 fontsize=10.5, color=BIRU, pad=5)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color("#d0d7e2")
fig.suptitle("Satu bingkai wakil tiap taraf duty, detik ke-4 (ROI 64 x 64)",
             fontsize=12, color=BIRU, y=0.98)
fig.tight_layout()
fig.savefig(OUT / "fig_bingkai.png", bbox_inches="tight", pad_inches=0.12, facecolor="white")
plt.close(fig)

# ------------------------------------------------------- putaran sisa pada duty 0
def cari(duty: int, sebelum: str) -> dict:
    for b in baris:
        if b["kipas"] != duty:
            continue
        if sebelum == "rendah" and b["sebelum"] < 64:
            return b
        if sebelum == "tinggi" and b["sebelum"] >= 64:
            return b
    raise SystemExit(f"tidak ada kondisi duty {duty}/{sebelum}")


sisa = [
    (cari(0, sebelum="rendah"), "Duty 0 % sesudah duty 32", "kipas benar-benar diam"),
    (cari(0, sebelum="tinggi"), "Duty 0 % sesudah duty 160", "label 0 %, kipas masih berputar"),
]
fig, axes = plt.subplots(1, 2, figsize=(8.2, 4.4), dpi=200)
for ax, (b, judul, sub) in zip(axes, sisa):
    nama = berkas_pada(b["t_mulai_host"] + 4.0)
    ax.imshow(potong(nama, 300))
    ax.set_title(f"{judul}\n{sub}", fontsize=10.5, color=BIRU, pad=7)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color("#d0d7e2")
fig.tight_layout()
fig.savefig(OUT / "fig_sisa_putar.png", bbox_inches="tight", pad_inches=0.12, facecolor="white")
plt.close(fig)
print("bingkai:", [(b["no"], b["kipas"], b["sebelum"]) for b, _, _ in sisa])


# ---------------------------------------------------------------- MAE per model
model = ["Penebak rata-rata", "AE (penyandi beku)", "Non-DL (4 fitur)", "RNN (CNN-LSTM)", "CNN (10 bingkai)", "TL (MobileNetV3-S)"]
mae = [27.9, 24.8, 19.3, 14.4, 14.4, 12.4]
warna = [ABU, "#b8c2d4", "#8fa8cf", "#5b7fb8", "#3a5f9e", ORANYE]

fig, ax = plt.subplots(figsize=(8.4, 4.2), dpi=200)
y = np.arange(len(model))
ax.barh(y, mae, color=warna, height=0.62)
for i, v in enumerate(mae):
    ax.text(v + 0.5, i, f"{v:.1f}".replace(".", ","), va="center", fontsize=11, color="#243043")
ax.axvline(27.9, color=ABU, ls=":", lw=1.2)
ax.set_yticks(y); ax.set_yticklabels(model, fontsize=10.5)
ax.set_xlabel("MAE validasi (% duty) — makin kecil makin baik", fontsize=10.5)
ax.set_xlim(0, 32)
ax.invert_yaxis()
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.grid(axis="x", color="#e6eaf1", lw=0.8)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(OUT / "fig_mae_model.png", bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------------------------------------------------------------- MAE per taraf duty
duty = [0, 32, 64, 96, 128, 160, 192, 224, 255]
seri = {
    "Penebak rata-rata": ([50.1, 37.6, 25.0, 12.5, 0.1, 12.6, 25.2, 37.7, 49.9], ABU, "--"),
    "AE": ([20.6, 38.6, 27.2, 13.6, 0.7, 11.6, 23.8, 36.0, 50.9], "#b8c2d4", "-"),
    "CNN": ([20.4, 9.5, 13.9, 13.3, 9.9, 6.2, 9.4, 14.2, 32.4], "#3a5f9e", "-"),
    "RNN": ([18.4, 9.5, 15.4, 16.6, 15.1, 9.1, 7.8, 9.9, 27.9], "#7d9dc9", "-"),
    "TL": ([21.8, 10.3, 14.2, 15.8, 7.4, 9.1, 9.7, 6.3, 16.9], ORANYE, "-"),
}
fig, ax = plt.subplots(figsize=(9.2, 4.6), dpi=200)
xs = np.arange(len(duty))
for nama, (nilai, warna_, gaya) in seri.items():
    ax.plot(xs, nilai, gaya, marker="o", ms=4.5, lw=2.6 if nama == "TL" else 1.7,
            color=warna_, label=nama, zorder=4 if nama == "TL" else 3)
ax.axvspan(7.5, 8.5, color="#f7e3c4", alpha=0.6, zorder=0)
ax.annotate("taraf tertinggi paling sulit:\nTL 16,9 — CNN 32,4", xy=(8, 16.9), xytext=(5.4, 44),
            fontsize=9, color="#8a6220",
            arrowprops=dict(arrowstyle="->", color="#c9a05a", lw=1.0))
ax.set_xticks(xs)
ax.set_xticklabels([f"{d}\n({d/255*100:.0f} %)".replace(".", ",") for d in duty], fontsize=9.5)
ax.set_ylabel("MAE per taraf duty (% duty)", fontsize=10.5)
ax.set_xlabel("Duty PWM kipas (persen yang diperintahkan)", fontsize=10.5)
ax.set_ylim(0, 56)
ax.legend(fontsize=9.5, ncol=5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.12))
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.grid(axis="y", color="#e6eaf1", lw=0.8)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(OUT / "fig_mae_duty.png", bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------------------------------------------------------------- energi beda-bingkai
energi_awal = [20.9, 12.9, 13.3, 16.4, 13.1, 12.7, 15.2, 11.7, 14.9]
energi_stabil = [25.0, 16.3, 10.1, 10.8, 5.9, 5.3, 4.9, 4.3, 6.0]
fig, ax = plt.subplots(figsize=(8.6, 4.3), dpi=200)
xs = np.arange(len(duty))
ax.plot(xs, energi_awal, "--", marker="o", color=ABU, lw=1.8, label="detik 0–1 (transien, dibuang)")
ax.plot(xs, energi_stabil, "-", marker="o", color=BIRU, lw=2.8, label="detik 3–5 (dipakai)")
ax.set_xticks(xs)
ax.set_xticklabels([str(d) for d in duty])
ax.set_xlabel("Duty PWM kipas", fontsize=10.5)
ax.set_ylabel("Energi beda-bingkai (x1000)", fontsize=10.5)
ax.set_ylim(0, 29)
ax.legend(fontsize=9.5, frameon=False, loc="upper right")
ax.annotate("duty 32: 16,3", xy=(1, 16.3), xytext=(1.7, 22.0), fontsize=9.5, color=BIRU,
            arrowprops=dict(arrowstyle="-", color=BIRU, lw=0.9))
ax.annotate("duty 224: 4,3", xy=(7, 4.3), xytext=(7.2, 12.5), fontsize=9.5, color=BIRU,
            arrowprops=dict(arrowstyle="-", color=BIRU, lw=0.9))
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.grid(axis="y", color="#e6eaf1", lw=0.8)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(OUT / "fig_energi.png", bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------------------------------------------------------------- ringkasan JSON untuk dokumen
ringkas = {
    "model": dict(zip(model, mae)),
    "bingkai": [{"no": p[0]["no"], "duty": p[0]["kipas"], "sebelum": p[0]["sebelum"]} for p in sisa],
}
(OUT / "ringkas.json").write_text(json.dumps(ringkas, indent=2), encoding="utf-8")
print("selesai ->", OUT)
