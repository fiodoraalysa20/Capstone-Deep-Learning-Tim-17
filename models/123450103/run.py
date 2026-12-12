"""Jalur TL (123450103): Transfer Learning pretrained CNN atas urutan 10 frame (10 fps).

    python models/123450103/run.py --seed 1 [--final]
    python models/123450103/run.py --seed 1 --sesi-dir proyek_kipas_simulasi/data/simulasi/t17_20261104_111608
"""
from __future__ import annotations

import argparse
import copy
from datetime import datetime
import importlib.util
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR))
from src.common.evaluate import metrik_regresi  # noqa: E402
from src.protokol import data  # noqa: E402  (protokol tim yang dibekukan)

NIM = Path(__file__).resolve().parent.name
JALUR = "tl"


def _muat_modul_model():
    spec = importlib.util.spec_from_file_location("tl_model_123450103", Path(__file__).with_name("model.py"))
    modul = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = modul
    spec.loader.exec_module(modul)
    return modul


def _atur_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(int(os.environ.get("TIM_THREADS", "4")))


def _validasi_input_video(X: np.ndarray, nama: str) -> None:
    bentuk_wajib = (data.PANJANG_URUTAN, data.UKURAN_CROP[0], data.UKURAN_CROP[1])
    if X.ndim != 4 or tuple(X.shape[1:]) != bentuk_wajib:
        raise SystemExit(
            f"[ERROR] Jalur TL ({NIM}) hanya menerima masukan video 4D (N, {bentuk_wajib[0]}, "
            f"{bentuk_wajib[1]}, {bentuk_wajib[2]}), tetapi {nama} berbentuk {X.shape}. "
            "Model tidak memakai fallback sensor 2D. Pastikan sumber data memiliki folder 'kamera/' "
            "atau 'conditions.csv' (gunakan --sesi-dir untuk uji simulasi)."
        )


def _ekstrak_sekuens_batch(model: nn.Module, X: np.ndarray, batch_size: int = 32, label: str = "") -> torch.Tensor:
    """Ekstrak sekuens fitur per-frame (N, T, D) tanpa agregasi temporal — untuk mode frozen."""
    model.eval()
    hasil: list[torch.Tensor] = []
    n = len(X)
    with torch.no_grad():
        for i in range(0, n, batch_size):
            xb = torch.from_numpy(np.ascontiguousarray(X[i : i + batch_size], dtype=np.float32))
            hasil.append(model.ekstrak_sekuens_fitur(xb).cpu())
            if label and ((i + len(xb)) == n or ((i // batch_size) + 1) % 8 == 0):
                print(f"[{JALUR.upper()}] Ekstraksi sekuens {label}: {i + len(xb)}/{n}", flush=True)
    return torch.cat(hasil, dim=0)


def _prediksi_batch(model: nn.Module, X: np.ndarray, batch_size: int = 32) -> np.ndarray:
    model.eval()
    keluaran: list[np.ndarray] = []
    with torch.no_grad():
        for i in range(0, len(X), batch_size):
            xb = torch.from_numpy(np.ascontiguousarray(X[i : i + batch_size], dtype=np.float32))
            keluaran.append(model(xb).cpu().numpy())
    return np.concatenate(keluaran, axis=0)


def _prediksi_temporal_head(model: nn.Module, sekuens: torch.Tensor, batch_size: int = 128) -> np.ndarray:
    """Jalankan modul temporal + regression head pada cache sekuens fitur (N, T, D)."""
    model.eval()
    keluaran: list[np.ndarray] = []
    with torch.no_grad():
        for i in range(0, len(sekuens), batch_size):
            sb = sekuens[i : i + batch_size]
            pred = model.prediksi_dari_sekuens(sb)
            keluaran.append(pred.cpu().numpy())
    return np.concatenate(keluaran, axis=0)


def _ukur_latensi_ms(model: nn.Module, contoh: np.ndarray, ulang: int = 10) -> float:
    model.eval()
    x = torch.from_numpy(np.ascontiguousarray(contoh[:1], dtype=np.float32))
    waktu: list[float] = []
    with torch.no_grad():
        for _ in range(ulang + 3):
            t0 = time.perf_counter()
            model(x)
            waktu.append(time.perf_counter() - t0)
    return round(float(np.median(waktu[3:])) * 1000.0, 2)


def _ukur_onnx_kb(model: nn.Module, contoh: np.ndarray, out_onnx: Path) -> float | None:
    model.eval()
    x = torch.from_numpy(np.ascontiguousarray(contoh[:1], dtype=np.float32))
    try:
        torch.onnx.export(
            model,
            x,
            str(out_onnx),
            input_names=["video_10_frame"],
            output_names=["duty_persen"],
            opset_version=18,
        )
        return round(out_onnx.stat().st_size / 1024.0, 2)
    except Exception as exc:
        print(f"[{JALUR.upper()}] Ekspor ONNX dilewati ({exc})", flush=True)
        return None


def _latih_model(
    model: nn.Module,
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    *,
    seed: int,
    epochs: int,
    batch_size: int,
    lr: float,
    weight_decay: float,
    train_mode: str,
) -> tuple[dict, torch.Tensor | None]:
    gen = torch.Generator().manual_seed(seed)
    criterion = nn.L1Loss()
    params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.Adam(params, lr=lr, weight_decay=weight_decay)

    sekuens_val_cache: torch.Tensor | None = None
    if train_mode == "frozen":
        # Pada mode frozen, backbone tidak diperbarui dan selalu eval(), sehingga sekuens
        # fitur per frame dapat diekstrak sekali. Modul temporal + head dilatih atas cache.
        sekuens_train = _ekstrak_sekuens_batch(model, X_train, batch_size=max(batch_size, 32), label="train")
        sekuens_val_cache = _ekstrak_sekuens_batch(model, X_val, batch_size=max(batch_size, 32), label="val")
        dataset = TensorDataset(
            sekuens_train,
            torch.from_numpy(np.ascontiguousarray(y_train, dtype=np.float32)),
        )
        # Modul yang dilatih: temporal + head (bukan backbone)
        class _TemporalHead(nn.Module):
            def __init__(self, temporal, head):
                super().__init__()
                self.temporal = temporal
                self.head = head
            def forward(self, seq):
                return self.head(self.temporal(seq)).squeeze(-1)

        modul_latih: nn.Module = _TemporalHead(model.temporal, model.head)
    else:
        dataset = TensorDataset(
            torch.from_numpy(np.ascontiguousarray(X_train, dtype=np.float32)),
            torch.from_numpy(np.ascontiguousarray(y_train, dtype=np.float32)),
        )
        modul_latih = model

    loader = DataLoader(dataset, batch_size=batch_size, shuffle=True, generator=gen)

    best_mae = float("inf")
    best_epoch = 0
    best_state = copy.deepcopy(model.state_dict())
    riwayat: list[dict[str, float | int]] = []

    for ep in range(1, epochs + 1):
        model.train()
        total_loss = 0.0
        for bx, by in loader:
            optimizer.zero_grad()
            pred = modul_latih(bx).squeeze(-1)
            loss = criterion(pred, by)
            loss.backward()
            optimizer.step()
            total_loss += float(loss.item()) * len(by)

        train_mae = total_loss / len(y_train)
        if sekuens_val_cache is not None:
            pred_val = _prediksi_temporal_head(model, sekuens_val_cache)
        else:
            pred_val = _prediksi_batch(model, X_val, batch_size=max(batch_size, 32))
        val_mae = float(np.abs(y_val.astype(np.float64) - pred_val.astype(np.float64)).mean())
        riwayat.append({"epoch": ep, "train_mae": round(train_mae, 4), "val_mae": round(val_mae, 4)})
        print(
            f"[{JALUR.upper()}] epoch {ep:2d}/{epochs} | train_mae={train_mae:.4f} | val_mae={val_mae:.4f}",
            flush=True,
        )
        if val_mae < best_mae:
            best_mae = val_mae
            best_epoch = ep
            best_state = copy.deepcopy(model.state_dict())

    model.load_state_dict(best_state)
    return {"epoch_terbaik": best_epoch, "val_mae_terbaik": round(best_mae, 6), "riwayat": riwayat}, sekuens_val_cache


def _simpan_histori(
    out: Path,
    *,
    mode_evaluasi: str,
    sumber_data: str,
    perangkat: str,
    metrik: dict[str, float],
    n_train: int,
    n_val: int,
    n_test: int,
    meta: dict,
) -> Path:
    """Simpan arsip per-eksperimen dan append indeks JSONL tanpa menimpa run sebelumnya."""
    waktu = datetime.now()
    cap_waktu = waktu.strftime("%Y%m%d_%H%M%S")
    runs_dir = out / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)

    nama_run = (
        f"{cap_waktu}_{meta['backbone']}_{meta['train_mode']}_{meta['head']}"
        f"_img{meta['img_size']}_seed{meta['seed']}.json"
    )
    berkas_detail = runs_dir / nama_run
    # Hindari tabrakan nama bila dua run selesai pada detik yang sama.
    indeks = 1
    while berkas_detail.exists():
        berkas_detail = runs_dir / (
            f"{cap_waktu}_{indeks}_{meta['backbone']}_{meta['train_mode']}_{meta['head']}"
            f"_img{meta['img_size']}_seed{meta['seed']}.json"
        )
        indeks += 1

    catatan_lengkap = {
        "timestamp": waktu.isoformat(timespec="seconds"),
        "mode_evaluasi": mode_evaluasi,
        "sumber_data": sumber_data,
        "perangkat": perangkat,
        "metrik": metrik,
        "n_train": n_train,
        "n_val": n_val,
        "n_test": n_test,
        **meta,
    }
    berkas_detail.write_text(
        json.dumps(catatan_lengkap, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    ringkas = {k: v for k, v in catatan_lengkap.items() if k != "riwayat"}
    ringkas["berkas_detail"] = str(berkas_detail.relative_to(AKAR)).replace("\\", "/")
    berkas_jsonl = out / "riwayat_eksperimen.jsonl"
    with berkas_jsonl.open("a", encoding="utf-8") as f:
        f.write(json.dumps(ringkas, ensure_ascii=False) + "\n")
    return berkas_detail


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    tl_mod = _muat_modul_model()

    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--final", action="store_true", help="sprint terakhir: evaluasi data uji sekali")
    ap.add_argument("--perangkat", default="cpu laptop")
    ap.add_argument("--backbone", choices=tl_mod.KANDIDAT_BACKBONE, default="resnet18")
    ap.add_argument("--train-mode", choices=("frozen", "partial"), default="frozen")
    ap.add_argument("--temporal-type", choices=("conv1d", "avg"), default="conv1d",
                    help="Jenis agregasi temporal: conv1d (peka urutan) atau avg (rata-rata)")
    ap.add_argument("--temporal-dim", type=int, default=128,
                    help="Dimensi output modul Temporal Conv1D (hanya berlaku untuk --temporal-type conv1d)")
    ap.add_argument("--head", choices=("linear", "mlp"), default="mlp")
    ap.add_argument("--img-size", type=int, default=128)
    ap.add_argument("--epochs", type=int, default=10)
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--weight-decay", type=float, default=0.0)
    ap.add_argument("--dropout", type=float, default=0.2)
    ap.add_argument("--sesi-dir", type=str, default=None, help="Opsional: folder sesi simulasi")
    ap.add_argument("--skip-onnx", action="store_true", help="Lewati pengukuran ukuran ONNX")
    args = ap.parse_args()

    tugas = getattr(data, "TUGAS", "klasifikasi")
    if tugas != "regresi":
        raise SystemExit(f"[ERROR] TUGAS protokol harus 'regresi', ditemukan '{tugas}'.")

    _atur_seed(args.seed)
    t0 = time.time()

    sesi_path = Path(args.sesi_dir).resolve() if args.sesi_dir else None
    data_resmi_path = Path(data.DATA_DIR).resolve()
    pakai_data_resmi = (sesi_path is None) or (sesi_path == data_resmi_path)

    X_train, y_train, X_val, y_val, X_test, y_test = data.muat(sesi_path)
    _validasi_input_video(X_train, "X_train")
    _validasi_input_video(X_val, "X_val")
    if X_test is not None and len(X_test) > 0:
        _validasi_input_video(X_test, "X_test")

    print(
        f"[{JALUR.upper()}] backbone={args.backbone} | mode={args.train_mode} | "
        f"temporal={args.temporal_type} | head={args.head} | img_size={args.img_size} | resmi={pakai_data_resmi}",
        flush=True,
    )
    print(
        f"[{JALUR.upper()}] Data: train={X_train.shape}, val={X_val.shape}, test={X_test.shape}",
        flush=True,
    )

    model = tl_mod.buat_model(
        backbone=args.backbone,
        train_mode=args.train_mode,
        temporal_type=args.temporal_type,
        temporal_dim=args.temporal_dim,
        head_type=args.head,
        img_size=args.img_size,
        dropout=args.dropout,
    )
    n_total_param = sum(p.numel() for p in model.parameters())
    n_latih_param = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"[{JALUR.upper()}] Parameter: total={n_total_param:,} | terlatih={n_latih_param:,}", flush=True)

    info_latih, sekuens_val_cache = _latih_model(
        model,
        X_train,
        y_train,
        X_val,
        y_val,
        seed=args.seed,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        weight_decay=args.weight_decay,
        train_mode=args.train_mode,
    )

    if sekuens_val_cache is not None:
        pred_val = _prediksi_temporal_head(model, sekuens_val_cache)
    else:
        pred_val = _prediksi_batch(model, X_val, batch_size=max(args.batch_size, 32))
    assert pred_val.shape == y_val.shape, f"Ukuran keluaran {pred_val.shape} != {y_val.shape}"

    pred_test = None
    if args.final and X_test is not None:
        pred_test = _prediksi_batch(model, X_test, batch_size=max(args.batch_size, 32))
        assert pred_test.shape == y_test.shape, f"Ukuran keluaran uji {pred_test.shape} != {y_test.shape}"

    durasi = time.time() - t0
    out = AKAR / "results" / NIM
    out.mkdir(parents=True, exist_ok=True)

    latensi_ms = _ukur_latensi_ms(model, X_val)
    onnx_kb = None if args.skip_onnx else _ukur_onnx_kb(model, X_val, out / f"model_{args.backbone}.onnx")

    meta = {
        "nim": NIM,
        "jalur": JALUR,
        "seed": args.seed,
        "backbone": args.backbone,
        "train_mode": args.train_mode,
        "temporal_type": args.temporal_type,
        "temporal_dim": args.temporal_dim,
        "head": args.head,
        "img_size": args.img_size,
        "epochs": args.epochs,
        "batch_size": args.batch_size,
        "lr": args.lr,
        "weight_decay": args.weight_decay,
        "dropout": args.dropout,
        "parameter_total": n_total_param,
        "parameter_terlatih": n_latih_param,
        "latensi_ms": latensi_ms,
        "onnx_kb": onnx_kb,
        "durasi_detik": round(durasi, 2),
        **info_latih,
    }

    if pakai_data_resmi:
        np.save(out / "pred_val.npy", np.asarray(pred_val, dtype=np.float32))
        perintah = [
            sys.executable,
            "-m",
            "src.common.evaluate",
            "--nim",
            NIM,
            "--model",
            JALUR,
            "--seed",
            str(args.seed),
            "--pred-val",
            str(out / "pred_val.npy"),
            "--durasi",
            f"{durasi:.1f}",
            "--perangkat",
            args.perangkat,
        ]
        if pred_test is not None:
            np.save(out / "pred_test.npy", np.asarray(pred_test, dtype=np.float32))
            perintah += ["--pred-test", str(out / "pred_test.npy")]
        subprocess.run(perintah, check=True, cwd=AKAR)
        (out / "ringkasan_tl.json").write_text(
            json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        metrik_resmi = json.loads((out / "metrics.json").read_text(encoding="utf-8"))["metrik"]
        berkas_hist = _simpan_histori(
            out,
            mode_evaluasi="resmi",
            sumber_data=str(data_resmi_path),
            perangkat=args.perangkat,
            metrik=metrik_resmi,
            n_train=int(len(y_train)),
            n_val=int(len(y_val)),
            n_test=int(len(y_test)) if pred_test is not None else 0,
            meta=meta,
        )
        print(
            f"[{JALUR.upper()}] Histori tersimpan -> {berkas_hist.relative_to(AKAR)}",
            flush=True,
        )
    else:
        # src.common.evaluate selalu membaca data/, sehingga pada --sesi-dir simulasi
        # metrik dihitung langsung terhadap y_val/y_test dari sesi_path yang sama.
        np.save(out / "simulasi_pred_val.npy", np.asarray(pred_val, dtype=np.float32))
        metrik = {f"val_{k}": round(float(v), 6) for k, v in metrik_regresi(y_val, pred_val).items()}
        if pred_test is not None:
            np.save(out / "simulasi_pred_test.npy", np.asarray(pred_test, dtype=np.float32))
            metrik.update(
                {f"test_{k}": round(float(v), 6) for k, v in metrik_regresi(y_test, pred_test).items()}
            )
        hasil_simulasi = {
            "sumber_data": str(sesi_path),
            "perangkat": args.perangkat,
            "metrik": metrik,
            "n_train": int(len(y_train)),
            "n_val": int(len(y_val)),
            "n_test": int(len(y_test)) if pred_test is not None else 0,
            **meta,
        }
        jalur_sim = out / "simulasi_metrics.json"
        jalur_sim.write_text(
            json.dumps(hasil_simulasi, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        berkas_hist = _simpan_histori(
            out,
            mode_evaluasi="simulasi",
            sumber_data=str(sesi_path),
            perangkat=args.perangkat,
            metrik=metrik,
            n_train=int(len(y_train)),
            n_val=int(len(y_val)),
            n_test=int(len(y_test)) if pred_test is not None else 0,
            meta=meta,
        )
        print(
            f"[{JALUR.upper()}] Evaluasi simulasi (sesi={sesi_path.name}): "
            f"{json.dumps(metrik)} -> {jalur_sim.relative_to(AKAR)} "
            f"(histori: {berkas_hist.relative_to(AKAR)})",
            flush=True,
        )


if __name__ == "__main__":
    main()
