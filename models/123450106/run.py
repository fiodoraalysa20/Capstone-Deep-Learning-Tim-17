"""Jalur RNN (123450106): CNN2D per-frame + GRU/LSTM atas urutan 10 frame (10 fps).

    python models/123450106/run.py --seed 1
"""
from __future__ import annotations

import argparse
from datetime import datetime
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch

AKAR = Path(__file__).resolve().parents[2]
MODEL_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(AKAR))
sys.path.insert(0, str(MODEL_DIR))

from src.protokol import data  # noqa: E402
from evaluasi_tim import (  # noqa: E402
    _prediksi_batch,
    atur_seed,
    hitung_metrik_s0_s1,
    latih_konfigurasi,
    muat_info_val,
    validasi_video_4d,
)

NIM = MODEL_DIR.name
JALUR = "rnn"


def _simpan_arsip_run(out_dir: Path, payload: dict) -> Path:
    runs_dir = out_dir / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)
    cap = datetime.now().strftime("%Y%m%d_%H%M%S")
    nama = f"{cap}_{payload['rnn_type']}_{payload['input_mode']}_h{payload['hidden_dim']}_seed{payload['seed']}.json"
    berkas = runs_dir / nama
    berkas.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    ringkas = {k: v for k, v in payload.items() if k != "riwayat"}
    ringkas["berkas_detail"] = str(berkas.relative_to(AKAR)).replace("\\", "/")
    with (out_dir / "riwayat_eksperimen.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(ringkas, ensure_ascii=False) + "\n")
    return berkas


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--input-mode", choices=("raw", "diff"), default="diff")
    ap.add_argument("--rnn-type", choices=("gru", "lstm"), default="gru")
    ap.add_argument("--hidden-dim", type=int, default=64)
    ap.add_argument("--epochs", type=int, default=20)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--weight-decay", type=float, default=1e-4)
    ap.add_argument("--dropout", type=float, default=0.2)
    ap.add_argument("--final", action="store_true", help="evaluasi data uji sekali pada sprint akhir")
    ap.add_argument("--perangkat", default="cpu laptop")
    ap.add_argument("--sesi-dir", type=str, default=None, help="Opsional: folder sesi simulasi")
    args = ap.parse_args()

    if getattr(data, "TUGAS", "klasifikasi") != "regresi":
        raise SystemExit("[ERROR] Protokol tim menetapkan TUGAS = 'regresi'.")

    atur_seed(args.seed)
    t0 = time.time()

    sesi_path = Path(args.sesi_dir).resolve() if args.sesi_dir else None
    X_train, y_train, X_val, y_val, X_test, y_test = data.muat(sesi_path)
    validasi_video_4d(X_train, "X_train")
    validasi_video_4d(X_val, "X_val")
    if X_test is not None and len(X_test) > 0:
        validasi_video_4d(X_test, "X_test")

    print(
        f"[{JALUR.upper()}] seed={args.seed} | {args.rnn_type.upper()}(h={args.hidden_dim}) "
        f"| input={args.input_mode} | train={X_train.shape} | val={X_val.shape}",
        flush=True,
    )

    model, pred_val, info = latih_konfigurasi(
        X_train,
        y_train,
        X_val,
        y_val,
        seed=args.seed,
        input_mode=args.input_mode,
        rnn_type=args.rnn_type,
        hidden_dim=args.hidden_dim,
        task_mode="regresi",
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        weight_decay=args.weight_decay,
        dropout=args.dropout,
    )

    pred_test = None
    if args.final and X_test is not None:
        pred_test = np.clip(_prediksi_batch(model, X_test), 0.0, 100.0).astype(np.float32)

    assert pred_val.shape == y_val.shape, f"Ukuran keluaran {pred_val.shape} != {y_val.shape}"

    duty_val, sisa_val = muat_info_val(sesi_path, len(y_val))
    metrik_rinci = hitung_metrik_s0_s1(y_val, pred_val, sisa_val=sisa_val, duty_val=duty_val)

    durasi = time.time() - t0
    folder_output = AKAR / "results" / NIM
    folder_output.mkdir(parents=True, exist_ok=True)
    file_pred_val = folder_output / "pred_val.npy"
    np.save(file_pred_val, np.asarray(pred_val, dtype=np.float32))

    cmd = [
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
        str(file_pred_val),
        "--durasi",
        f"{durasi:.1f}",
        "--perangkat",
        args.perangkat,
    ]
    if pred_test is not None:
        file_pred_test = folder_output / "pred_test.npy"
        np.save(file_pred_test, pred_test)
        cmd.extend(["--pred-test", str(file_pred_test)])

    subprocess.run(cmd, check=True, cwd=AKAR)

    metrics_resmi = json.loads((folder_output / "metrics.json").read_text("utf-8"))
    arsip = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "seed": args.seed,
        "input_mode": args.input_mode,
        "rnn_type": args.rnn_type,
        "hidden_dim": args.hidden_dim,
        "epochs": args.epochs,
        "batch_size": args.batch_size,
        "lr": args.lr,
        "weight_decay": args.weight_decay,
        "dropout": args.dropout,
        "perangkat": args.perangkat,
        "durasi_total_detik": round(durasi, 2),
        "metrics_resmi": metrics_resmi,
        "metrik_rinci": metrik_rinci,
        **info,
    }
    berkas = _simpan_arsip_run(folder_output, arsip)
    print(
        f"[{JALUR.upper()}] S0 MAE={metrik_rinci['val_mae_s0']} | "
        f"S1(tanpa sisa)={metrik_rinci.get('val_mae_s1_tanpa_sisa')} | "
        f"param={info['n_parameter']} | arsip={berkas.relative_to(AKAR)}",
        flush=True,
    )


if __name__ == "__main__":
    main()
