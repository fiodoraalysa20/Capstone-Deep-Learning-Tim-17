"""Eksperimen ablation terkontrol Sprint 2 jalur RNN (123450106) pada split data primer identik.

Menjalankan 1x pemuatan `data.muat()` lalu mengevaluasi (seed=1):
1. Pembanding non-DL tim (N0 energi saja, N1 fitur4 tekstur, baseline rata-rata latih)
2. Ablation arsitektur RNN & sinyal temporal (Sprint 1 baseline vs raw GRU vs diff LSTM vs diff GRU)
3. Ablation tugas utama pembimbing: Regresi % duty (T0) vs Klasifikasi 9 taraf duty (T1, termasuk kebingungan 224 vs 255)
4. Analisis S0 (semua klip val) vs S1 (tanpa klip duty 0 berputar sisa) untuk seluruh varian.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

AKAR = Path(__file__).resolve().parents[2]
MODEL_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(AKAR))
sys.path.insert(0, str(MODEL_DIR))

from src.protokol import data  # noqa: E402
from evaluasi_tim import (  # noqa: E402
    evaluasi_non_dl,
    hitung_metrik_klasifikasi,
    hitung_metrik_s0_s1,
    latih_konfigurasi,
    muat_info_val,
    validasi_video_4d,
)


def main() -> None:
    X_train, y_train, X_val, y_val, _, _ = data.muat()
    validasi_video_4d(X_train, "X_train")
    validasi_video_4d(X_val, "X_val")
    duty_val, sisa_val = muat_info_val(None, len(y_val))

    print(f"[ABLATION] Data primer siap: train={X_train.shape}, val={X_val.shape}", flush=True)
    non_dl = evaluasi_non_dl(X_train, y_train, X_val, y_val, sisa_val=sisa_val, duty_val=duty_val)
    print(f"[ABLATION] Non-DL: {json.dumps(non_dl)}", flush=True)

    varian_specs = [
        {
            "id": "A0_sprint1_gru32_raw_5ep",
            "deskripsi": "Baseline Sprint 1 (raw 1-ch, GRU h=32, 5 epoch, lr=1e-3, tanpa scheduler/best-ckpt)",
            "input_mode": "raw",
            "rnn_type": "gru",
            "hidden_dim": 32,
            "task_mode": "regresi",
            "epochs": 5,
            "lr": 1e-3,
            "weight_decay": 0.0,
            "dropout": 0.1,
            "pakai_scheduler": False,
            "simpan_best": False,
        },
        {
            "id": "A1_raw_gru64_15ep",
            "deskripsi": "Regresi, input raw 1-ch (tanpa beda-frame), GRU h=64, 15 epoch, AdamW + CosineAnnealing",
            "input_mode": "raw",
            "rnn_type": "gru",
            "hidden_dim": 64,
            "task_mode": "regresi",
            "epochs": 15,
            "lr": 2e-3,
            "weight_decay": 1e-4,
            "dropout": 0.2,
            "pakai_scheduler": True,
            "simpan_best": True,
        },
        {
            "id": "A2_diff_lstm64_15ep",
            "deskripsi": "Regresi, input diff 2-ch (frame+beda-frame), LSTM h=64, 15 epoch, AdamW + CosineAnnealing",
            "input_mode": "diff",
            "rnn_type": "lstm",
            "hidden_dim": 64,
            "task_mode": "regresi",
            "epochs": 15,
            "lr": 2e-3,
            "weight_decay": 1e-4,
            "dropout": 0.2,
            "pakai_scheduler": True,
            "simpan_best": True,
        },
        {
            "id": "T0_diff_gru64_regresi",
            "deskripsi": "T0 Final Regresi: input diff 2-ch, GRU h=64, 15 epoch, AdamW + CosineAnnealing",
            "input_mode": "diff",
            "rnn_type": "gru",
            "hidden_dim": 64,
            "task_mode": "regresi",
            "epochs": 15,
            "lr": 2e-3,
            "weight_decay": 1e-4,
            "dropout": 0.2,
            "pakai_scheduler": True,
            "simpan_best": True,
        },
        {
            "id": "T1_diff_gru64_klasifikasi",
            "deskripsi": "T1 Klasifikasi 9 taraf duty: input diff 2-ch, GRU h=64, 15 epoch, CrossEntropy",
            "input_mode": "diff",
            "rnn_type": "gru",
            "hidden_dim": 64,
            "task_mode": "klasifikasi",
            "epochs": 15,
            "lr": 2e-3,
            "weight_decay": 1e-4,
            "dropout": 0.2,
            "pakai_scheduler": True,
            "simpan_best": True,
        },
    ]

    hasil_varian: dict[str, dict] = {}
    for sp in varian_specs:
        print(f"[ABLATION] Menjalankan {sp['id']} ...", flush=True)
        _, out_val, info = latih_konfigurasi(
            X_train,
            y_train,
            X_val,
            y_val,
            seed=1,
            input_mode=sp["input_mode"],
            rnn_type=sp["rnn_type"],
            hidden_dim=sp["hidden_dim"],
            task_mode=sp["task_mode"],
            epochs=sp["epochs"],
            lr=sp["lr"],
            weight_decay=sp["weight_decay"],
            dropout=sp["dropout"],
            pakai_scheduler=sp["pakai_scheduler"],
            simpan_best=sp["simpan_best"],
        )
        if sp["task_mode"] == "klasifikasi":
            metrik = hitung_metrik_klasifikasi(y_val, out_val, sisa_val=sisa_val, duty_val=duty_val)
        else:
            metrik = hitung_metrik_s0_s1(y_val, out_val, sisa_val=sisa_val, duty_val=duty_val)

        ringkas_info = {k: v for k, v in info.items() if k != "riwayat"}
        hasil_varian[sp["id"]] = {
            "deskripsi": sp["deskripsi"],
            "task_mode": sp["task_mode"],
            "metrik": metrik,
            **ringkas_info,
        }
        print(
            f"[ABLATION] {sp['id']} -> S0_MAE={metrik['val_mae_s0']} | "
            f"S1_MAE={metrik.get('val_mae_s1_tanpa_sisa')} | durasi={info['durasi_latih_s']}s",
            flush=True,
        )

    out_path = AKAR / "results" / "123450106" / "ablation_summary.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ringkasan = {
        "n_train": int(len(y_train)),
        "n_val": int(len(y_val)),
        "non_dl": non_dl,
        "varian": hasil_varian,
    }
    out_path.write_text(json.dumps(ringkasan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[ABLATION] Tersimpan -> {out_path.relative_to(AKAR)}", flush=True)


if __name__ == "__main__":
    main()
