
"""Autoencoder regresi kecepatan kipas - NIM 123450068."""
from __future__ import annotations

import argparse
import copy
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR))

from src.protokol import data

NIM = Path(__file__).resolve().parent.name
JALUR = "ae"


class AutoencoderRegresi(nn.Module):
    def __init__(self, jumlah_fitur=18):
        super().__init__()

        self.encoder = nn.Sequential(
            nn.Linear(jumlah_fitur, 32),
            nn.ReLU(),
            nn.Linear(32, 8),
            nn.ReLU(),
        )

        self.decoder = nn.Sequential(
            nn.Linear(8, 32),
            nn.ReLU(),
            nn.Linear(32, jumlah_fitur),
        )

        self.regression_head = nn.Sequential(
            nn.Linear(8, 16),
            nn.ReLU(),
            nn.Linear(16, 1),
            nn.Sigmoid(),
        )

    def forward(self, x):
        latent = self.encoder(x)
        rekonstruksi = self.decoder(latent)
        prediksi = self.regression_head(latent)
        return rekonstruksi, prediksi


def latih_dan_prediksi(seed, final):
    torch.manual_seed(seed)
    np.random.seed(seed)

    Xtr, ytr, Xva, yva, Xte, _ = data.muat()

    # Normalisasi berdasarkan data latih saja
    mu = Xtr.mean(axis=0)
    sd = Xtr.std(axis=0)
    sd[sd < 1e-6] = 1.0

    Xtr = (Xtr - mu) / sd
    Xva = (Xva - mu) / sd

    if Xte is not None:
        Xte = (Xte - mu) / sd

    # Target dalam skala 0 sampai 1
    ytr = ytr / 100.0
    yva = yva / 100.0
    X = torch.tensor(Xtr, dtype=torch.float32)
    y = torch.tensor(ytr, dtype=torch.float32).reshape(-1, 1)
    X_valid = torch.tensor(Xva, dtype=torch.float32)

    generator = torch.Generator().manual_seed(seed)
    loader = DataLoader(
        TensorDataset(X, y),
        batch_size=16,
        shuffle=True,
        generator=generator,
    )

    model = AutoencoderRegresi(X.shape[1])

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=0.003,
        weight_decay=0.0001,
    )

    best_loss = float("inf")
    best_state = None
    patience = 30
    tunggu = 0

    for epoch in range(300):
        model.train()

        for xb, yb in loader:
            optimizer.zero_grad()

            rekonstruksi, prediksi = model(xb)

            loss_rek = nn.functional.mse_loss(rekonstruksi, xb)
            loss_reg = nn.functional.mse_loss(prediksi, yb)

            loss = loss_reg + 0.2 * loss_rek
            loss.backward()
            optimizer.step()

        model.eval()
        with torch.no_grad():
            rek_val, pred_val = model(X_valid)

            val_loss = (
    nn.functional.mse_loss(
        pred_val,
        torch.tensor(yva, dtype=torch.float32).reshape(-1, 1)
    )
    + 0.2 * nn.functional.mse_loss(rek_val, X_valid)
).item()

        if val_loss < best_loss:
            best_loss = val_loss
            best_state = copy.deepcopy(model.state_dict())
            tunggu = 0
        else:
            tunggu += 1

        if tunggu >= patience:
            break

    model.load_state_dict(best_state)
    model.eval()

    with torch.no_grad():
        pred_val = model(X_valid)[1].squeeze(-1).numpy() * 100.0

        pred_test = None
        if final and Xte is not None:
            X_uji = torch.tensor(Xte, dtype=torch.float32)
            pred_test = model(X_uji)[1].squeeze(-1).numpy() * 100.0

    return pred_val, pred_test


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--perangkat", default="cpu laptop")
    args = parser.parse_args()
    mulai = time.time()
    pred_val, _ = latih_dan_prediksi(args.seed, False)
    durasi = time.time() - mulai

    out = AKAR / "results" / NIM / "ae_fitur"
    out.mkdir(parents=True, exist_ok=True)

    file_pred = out / f"pred_val_seed_{args.seed}.npy"
    np.save(file_pred, pred_val)

    perintah = [
        sys.executable, "-m", "src.common.evaluate",
        "--nim", NIM,
        "--model", JALUR,
        "--seed", str(args.seed),
	"--pred-val", str(file_pred),
	"--out", str(out / f"metrics_seed_{args.seed}.json"),
        "--durasi", f"{durasi:.1f}",
        "--perangkat", args.perangkat,
    ]


    subprocess.run(perintah, check=True, cwd=AKAR)


if __name__ == "__main__":
    main()
