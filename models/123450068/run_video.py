
from pathlib import Path
import random
import argparse
import subprocess
import sys
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader


AKAR = Path(__file__).resolve().parents[2]
FOLDER = AKAR / "data" / "processed"
HASIL = AKAR / "results" / "123450068" / "ae_video"

BATCH_SIZE = 4
EPOCHS = 5
LEARNING_RATE = 0.001
UKURAN = 48
BOBOT_REKONSTRUKSI = 0.1


class DatasetVideo(Dataset):
    def __init__(self, indeks):
        self.indeks = np.asarray(indeks, dtype=np.int64)
        self.X = np.load(FOLDER / "X_video.npy", mmap_mode="r")
        self.y = np.load(FOLDER / "y_video.npy")

    def __len__(self):
        return len(self.indeks)

    def __getitem__(self, posisi):
        idx = self.indeks[posisi]
        gambar = np.array(self.X[idx], copy=True)
        gambar = torch.from_numpy(gambar)
        gambar = gambar.permute(0, 3, 1, 2).float() / 255.0

        gambar = F.interpolate(
            gambar,
            size=(UKURAN, UKURAN),
            mode="bilinear",
            align_corners=False,
        )

        target = torch.tensor(
            self.y[idx] / 255.0,
            dtype=torch.float32,
        )
        return gambar, target


class CNNEncoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(30, 8, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(8, 16, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(16, 32, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
        )

    def forward(self, x):
        return self.net(x)


class CNNDecoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.ConvTranspose2d(32, 16, 4, stride=2, padding=1),
            nn.ReLU(),
            nn.ConvTranspose2d(16, 8, 4, stride=2, padding=1),
            nn.ReLU(),
            nn.ConvTranspose2d(8, 30, 4, stride=2, padding=1),
            nn.Sigmoid(),
        )

    def forward(self, z):
        return self.net(z)


class AutoencoderVideo(nn.Module):
    def __init__(self):
        super().__init__()
        self.encoder = CNNEncoder()
        self.decoder = CNNDecoder()
        self.regression = nn.Sequential(
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Linear(16, 1),
            nn.Sigmoid(),
        )

    def forward(self, x):
        batch, frame, channel, tinggi, lebar = x.shape
        x = x.reshape(batch, frame * channel, tinggi, lebar)

        z = self.encoder(x)
        rekonstruksi = self.decoder(z)

        fitur = z.mean(dim=(2, 3))
        prediksi = self.regression(fitur).squeeze(1)

        rekonstruksi = rekonstruksi.reshape(
            batch, frame, channel, tinggi, lebar
        )
        return prediksi, rekonstruksi


def hitung_metrik(y_asli, y_prediksi):
    error = y_asli - y_prediksi
    mae = float(np.mean(np.abs(error)))
    rmse = float(np.sqrt(np.mean(error ** 2)))

    ss_res = np.sum(error ** 2)
    ss_tot = np.sum((y_asli - np.mean(y_asli)) ** 2)
    r2 = float(1 - ss_res / ss_tot) if ss_tot > 0 else 0.0

    return {"mae": mae, "rmse": rmse, "r2": r2}


def evaluasi(model, loader, device, criterion, bobot_rekonstruksi):
    model.eval()
    semua_prediksi = []
    semua_target = []
    total_loss = 0.0

    with torch.no_grad():
        for gambar, target in loader:
            gambar = gambar.to(device)
            target = target.to(device)

            prediksi, rekonstruksi = model(gambar)

            loss_reg = criterion(prediksi, target)
            loss_rek = criterion(rekonstruksi, gambar)
            loss = loss_reg + bobot_rekonstruksi * loss_rek

            total_loss += loss.item() * len(target)
            semua_prediksi.extend(
                (prediksi.cpu().numpy() * 255).tolist()
            )
            semua_target.extend(
                (target.cpu().numpy() * 255).tolist()
            )

    metrik = hitung_metrik(
        np.asarray(semua_target),
        np.asarray(semua_prediksi),
    )
    return total_loss / len(loader.dataset), metrik


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--nama", type=str, default="baseline")
    parser.add_argument("--lr", type=float, default=LEARNING_RATE)
    parser.add_argument("--bobot", type=float, default=BOBOT_REKONSTRUKSI)
    args = parser.parse_args()

    seed = args.seed
    nama = args.nama

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(2)

    device = torch.device("cpu")
    print("Perangkat:", device)
    print("Seed:", seed)
    print("Eksperimen:", nama)
    print("Learning rate:", args.lr)
    print("Bobot rekonstruksi:", args.bobot)

    split = np.load(FOLDER / "split_video.npz")
    train_data = DatasetVideo(split["train_idx"])
    val_data = DatasetVideo(split["val_idx"])

    train_loader = DataLoader(
        train_data, batch_size=BATCH_SIZE,
        shuffle=True, num_workers=0
    )
    val_loader = DataLoader(
        val_data, batch_size=BATCH_SIZE,
        shuffle=False, num_workers=0
    )

    model = AutoencoderVideo().to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)
    criterion = nn.MSELoss()

    HASIL.mkdir(parents=True, exist_ok=True)
    awalan = f"video_{nama}_seed_{seed}"
    file_model = HASIL / f"{awalan}.pt"
    file_metrik = HASIL / f"{awalan}_metrics.json"

    loss_terbaik = float("inf")
    metrik_val_terbaik = None
    patience = 0

    for epoch in range(EPOCHS):
        model.train()
        total_loss = 0.0

        for gambar, target in train_loader:
            gambar = gambar.to(device)
            target = target.to(device)

            optimizer.zero_grad()
            prediksi, rekonstruksi = model(gambar)

            loss_reg = criterion(prediksi, target)
            loss_rek = criterion(rekonstruksi, gambar)
            loss = loss_reg + args.bobot * loss_rek

            loss.backward()
            optimizer.step()
            total_loss += loss.item() * len(target)

        train_loss = total_loss / len(train_loader.dataset)
        val_loss, metrik_val = evaluasi(
            model, val_loader, device, criterion, args.bobot
        )

        print(
            f"Epoch {epoch + 1}/{EPOCHS} | "
            f"Train Loss: {train_loss:.5f} | "
            f"Val Loss: {val_loss:.5f} | "
            f"Val MAE: {metrik_val['mae']:.3f} | "
            f"Val RMSE: {metrik_val['rmse']:.3f} | "
            f"Val R2: {metrik_val['r2']:.4f}",
            flush=True,
        )

        if val_loss < loss_terbaik:
            loss_terbaik = val_loss
            metrik_val_terbaik = metrik_val
            patience = 0
            torch.save(model.state_dict(), file_model)
        else:
            patience += 1

        if patience >= 2:
            print("Early stopping.")
            break

        model.load_state_dict(
        torch.load(file_model, map_location=device, weights_only=True)
    )

    # Ambil prediksi validasi dari model terbaik
    model.eval()
    semua_prediksi = []

    with torch.no_grad():
        for gambar, _ in val_loader:
            gambar = gambar.to(device)
            prediksi, _ = model(gambar)
            semua_prediksi.extend(
                (prediksi.cpu().numpy().reshape(-1) * 100.0).tolist()
            )

    pred_val = np.asarray(semua_prediksi, dtype=np.float32)

    HASIL.mkdir(parents=True, exist_ok=True)
    file_pred = HASIL / f"pred_val_seed_{seed}.npy"
    file_metrik = HASIL / f"metrics_seed_{seed}.json"

    np.save(file_pred, pred_val)

    perintah = [
        sys.executable, "-m", "src.common.evaluate",
        "--nim", "123450068",
        "--model", "ae_video",
        "--seed", str(seed),
        "--pred-val", str(file_pred),
        "--out", str(file_metrik),
        "--perangkat", "cpu",
    ]

    subprocess.run(perintah, check=True, cwd=AKAR)

    print("Model:", file_model)
    print("Prediksi validasi:", file_pred)
    print("Metrik resmi:", file_metrik)


if __name__ == "__main__":
    main()                                      
if __name__ == "__main__":
    main()
