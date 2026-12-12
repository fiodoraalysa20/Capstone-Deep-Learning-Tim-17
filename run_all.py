"""Satu perintah reproduksi tim.

    python run_all.py [--seeds 1 2 3] [--final] [--hanya <nim> ...]

Menjalankan baseline dan ``models/<nim>/run.py`` setiap anggota untuk tiap seed, lalu
merakit ``reports/hasil_komparasi.md`` dari ``results/*/metrics.json``.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

AKAR = Path(__file__).resolve().parent


def jalankan(perintah: list[str]) -> None:
    print("$", " ".join(perintah), flush=True)
    subprocess.run(perintah, check=True, cwd=AKAR)


def format_baris(nim: str, model_nama: str, h: dict, test_col: str = "—") -> str:
    mt = h.get("metrik", {})
    seed = h.get("seed", "")
    durasi = f"{h.get('durasi_detik', 0):.0f}"
    perangkat = h.get("perangkat", "")
    if "val_mae" in mt:
        mae = f"{mt['val_mae']:.4f}"
        rmse = f"{mt.get('val_rmse', float('nan')):.4f}"
        if "test_mae" in mt:
            test_col = f"{mt['test_mae']:.4f}"
        return f"| {nim} | {model_nama} | {seed} | {mae} | {rmse} | {test_col} | {durasi} | {perangkat} |"
    acc = f"{mt.get('val_acc', float('nan')):.4f}"
    f1 = f"{mt.get('val_macro_f1', float('nan')):.4f}"
    if "test_acc" in mt:
        test_col = f"{mt['test_acc']:.4f}"
    return f"| {nim} | {model_nama} | {seed} | {acc} | {f1} | {test_col} | {durasi} | {perangkat} |"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--final", action="store_true")
    ap.add_argument("--hanya", nargs="*", default=None, help="NIM tertentu saja")
    ap.add_argument("--tanpa-baseline", action="store_true")
    a = ap.parse_args()

    if not a.tanpa_baseline:
        bl_file = AKAR / "src" / "common" / "baseline.py"
        if bl_file.exists():
            jalankan([sys.executable, "-m", "src.common.baseline", "--seed", str(a.seeds[0])])
        else:
            print("[info] src.common.baseline tidak ditemukan; melewati langkah baseline otomatis.")

    anggota = sorted(
        p for p in (AKAR / "models").iterdir()
        if p.is_dir() and (p / "run.py").exists()
        and p.name != "TEMPLATE" and (a.hanya is None or p.name in a.hanya)
    )
    ringkas: dict[str, list[dict]] = {}
    for m in anggota:
        for s in a.seeds:
            perintah = [sys.executable, str(m / "run.py"), "--seed", str(s)]
            if a.final and s == a.seeds[-1]:
                perintah.append("--final")
            jalankan(perintah)
            hasil = json.loads((AKAR / "results" / m.name / "metrics.json").read_text("utf-8"))
            ringkas.setdefault(m.name, []).append(hasil)

    baris = [
        "| NIM | Model | seed | val_mae / val_acc | val_rmse / val_macro_f1 | test | durasi (s) | perangkat |",
        "|---|---|---|---|---|---|---|---|",
    ]
    bl = AKAR / "results" / "baseline" / "metrics.json"
    if bl.exists():
        h = json.loads(bl.read_text("utf-8"))
        baris.append(format_baris("baseline", h.get("model", "baseline"), h, test_col="—"))
    for nim, daftar in ringkas.items():
        for h in daftar:
            baris.append(format_baris(nim, h.get("model", ""), h, test_col="—"))

    (AKAR / "reports").mkdir(exist_ok=True)
    out = AKAR / "reports" / "hasil_komparasi.md"
    out.write_text("# Hasil komparasi (dibangkitkan run_all.py)\n\n" + "\n".join(baris) + "\n", encoding="utf-8")
    print("tabel komparasi ->", out.relative_to(AKAR))


if __name__ == "__main__":
    main()
