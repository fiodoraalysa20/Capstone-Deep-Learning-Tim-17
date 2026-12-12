"""Ablation TL satu seed: regresi duty versus klasifikasi sembilan taraf."""
from __future__ import annotations

import argparse
import copy
import json
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

from run import _atur_seed, _muat_modul_model

AKAR = Path(__file__).resolve().parents[2]
PWM_LEVELS = np.array([0, 32, 64, 96, 128, 160, 192, 224, 255], dtype=np.float32)
DUTY_LEVELS = PWM_LEVELS / 255.0 * 100.0


class _TemporalClassifier(nn.Module):
    def __init__(self, temporal: nn.Module, head: nn.Module) -> None:
        super().__init__()
        self.temporal = temporal
        self.head = head

    def forward(self, sequence: torch.Tensor) -> torch.Tensor:
        return self.head(self.temporal(sequence))


def _kelas(y: np.ndarray) -> np.ndarray:
    return np.abs(y[:, None] - DUTY_LEVELS[None, :]).argmin(axis=1).astype(np.int64)


def _ekstrak(model: nn.Module, X: np.ndarray, batch_size: int = 32) -> torch.Tensor:
    model.eval()
    features: list[torch.Tensor] = []
    with torch.no_grad():
        for start in range(0, len(X), batch_size):
            batch = torch.from_numpy(np.ascontiguousarray(X[start : start + batch_size], dtype=np.float32))
            features.append(model.ekstrak_sekuens_fitur(batch).cpu())
    return torch.cat(features, dim=0)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=1e-3)
    args = parser.parse_args()

    from src.common import manifest, split
    from src.common.evaluate import akurasi, macro_f1, metrik_regresi
    from src.protokol import data

    _atur_seed(args.seed)
    t0 = time.time()
    X_train, y_train, X_val, y_val, _, _ = data.muat()
    model_module = _muat_modul_model()
    model = model_module.buat_model(
        backbone="mobilenet_v3_large",
        train_mode="frozen",
        temporal_type="conv1d",
        temporal_dim=128,
        head_type="mlp",
        img_size=128,
        dropout=0.2,
    )
    model.head = nn.Sequential(
        nn.Linear(128, 128),
        nn.ReLU(),
        nn.Dropout(p=0.2),
        nn.Linear(128, len(DUTY_LEVELS)),
    )
    classifier = _TemporalClassifier(model.temporal, model.head)
    train_features = _ekstrak(model, X_train)
    val_features = _ekstrak(model, X_val)
    y_train_classes = torch.from_numpy(_kelas(y_train))
    y_val_classes = _kelas(y_val)
    loader = DataLoader(
        TensorDataset(train_features, y_train_classes),
        batch_size=args.batch_size,
        shuffle=True,
        generator=torch.Generator().manual_seed(args.seed),
    )
    optimizer = torch.optim.Adam(classifier.parameters(), lr=args.lr)
    loss_fn = nn.CrossEntropyLoss()
    best_loss = float("inf")
    best_state = copy.deepcopy(classifier.state_dict())
    best_epoch = 0

    for epoch in range(1, args.epochs + 1):
        classifier.train()
        for sequence, labels in loader:
            optimizer.zero_grad()
            loss = loss_fn(classifier(sequence), labels)
            loss.backward()
            optimizer.step()

        classifier.eval()
        with torch.no_grad():
            val_logits = classifier(val_features)
            val_loss = float(loss_fn(val_logits, torch.from_numpy(y_val_classes)).item())
        if val_loss < best_loss:
            best_loss = val_loss
            best_epoch = epoch
            best_state = copy.deepcopy(classifier.state_dict())

    classifier.load_state_dict(best_state)
    classifier.eval()
    with torch.no_grad():
        logits = classifier(val_features).numpy()
    pred_classes = logits.argmax(axis=1)
    pred_duty = DUTY_LEVELS[pred_classes]
    true_classes = _kelas(y_val)
    index_224, index_255 = 7, 8
    result = {
        "varian": "T1_klasifikasi_9_taraf",
        "seed": args.seed,
        "backbone": "mobilenet_v3_large",
        "train_mode": "frozen",
        "temporal_type": "conv1d",
        "head": "mlp_9_kelas",
        "epochs": args.epochs,
        "batch_size": args.batch_size,
        "lr": args.lr,
        "best_epoch": best_epoch,
        "data_hash": manifest.data_hash(f"split:{split.SEED_SPLIT}".encode()),
        "n_train": int(len(y_train)),
        "n_val": int(len(y_val)),
        "n_test": 0,
        "accuracy": round(akurasi(true_classes, pred_classes), 6),
        "macro_f1": round(macro_f1(true_classes, pred_classes), 6),
        "val_regression_metrics": {
            key: round(float(value), 6)
            for key, value in metrik_regresi(y_val, pred_duty).items()
        },
        "confusion_224_255": {
            "n_224": int((true_classes == index_224).sum()),
            "true_224_pred_224": int(((true_classes == index_224) & (pred_classes == index_224)).sum()),
            "true_224_pred_255": int(((true_classes == index_224) & (pred_classes == index_255)).sum()),
            "n_255": int((true_classes == index_255).sum()),
            "true_255_pred_224": int(((true_classes == index_255) & (pred_classes == index_224)).sum()),
            "true_255_pred_255": int(((true_classes == index_255) & (pred_classes == index_255)).sum()),
        },
        "durasi_detik": round(time.time() - t0, 2),
    }

    out = AKAR / "results" / "123450103"
    out.mkdir(parents=True, exist_ok=True)
    np.save(out / "ablation_classification_pred_val.npy", pred_duty.astype(np.float32))
    (out / "ablation_classification.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
