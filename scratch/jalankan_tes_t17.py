"""Menjalankan tes tests/test_t17.py tanpa pytest terpasang (harness sederhana).

Menyediakan modul `pytest` tiruan minimal: approx, mark.skipif, mark.
Keluaran: status tiap tes + ringkasan lulus/gagal.
"""
from __future__ import annotations

import sys
import types
import traceback
from pathlib import Path

AKAR = Path(r"C:\Users\ginda fajar\workbench-workspace\deep-learning\Capstone-Deep-Learning-Tim-17\sprint\sprint-1")
sys.path.insert(0, str(AKAR))

mod = types.ModuleType("pytest")


class _Approx:
    def __init__(self, v, rel=1e-6, abs=1e-12):
        self.v, self.rel, self.abs = v, rel, abs

    def __eq__(self, other):
        try:
            return abs(float(other) - float(self.v)) <= max(self.abs, self.rel * abs(float(self.v)))
        except TypeError:
            return NotImplemented

    def __repr__(self):
        return f"approx({self.v})"


def approx(v, rel=1e-6, abs=1e-12):
    return _Approx(v, rel, abs)


class _Mark:
    def skipif(self, condition, reason=""):
        def deco(fn):
            fn._skip = bool(condition)
            fn._reason = reason
            return fn
        return deco


mod.approx = approx
mod.mark = _Mark()
mod.fail = lambda msg="": (_ for _ in ()).throw(AssertionError(msg))
sys.modules["pytest"] = mod

spec_file = AKAR / "tests" / "test_t17.py"
ns = {"__name__": "test_t17", "__file__": str(spec_file)}
code = compile(spec_file.read_text(encoding="utf-8"), str(spec_file), "exec")
exec(code, ns)

hasil = []
for nama, fn in list(ns.items()):
    if not nama.startswith("test_") or not callable(fn):
        continue
    if getattr(fn, "_skip", False):
        hasil.append((nama, "SKIPPED", getattr(fn, "_reason", "")))
        print(f"{nama} SKIPPED ({getattr(fn, '_reason', '')})", flush=True)
        continue
    try:
        fn()
        hasil.append((nama, "PASSED", ""))
        print(f"{nama} PASSED", flush=True)
    except Exception as e:  # noqa: BLE001
        hasil.append((nama, "FAILED", f"{type(e).__name__}: {e}"))
        print(f"{nama} FAILED {type(e).__name__}: {e}", flush=True)
        traceback.print_exc()

lulus = sum(1 for _, s, _ in hasil if s == "PASSED")
print(f"\nRingkasan: {lulus} passed, "
      f"{sum(1 for _, s, _ in hasil if s == 'FAILED')} failed, "
      f"{sum(1 for _, s, _ in hasil if s == 'SKIPPED')} skipped (total {len(hasil)})")

jenis = {k: v for k, v in ns.items() if k.startswith("test_")}
print("Tipe objek test yang ditemukan:", {k: type(v).__name__ for k, v in jenis.items()})
