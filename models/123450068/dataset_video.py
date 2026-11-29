
from pathlib import Path
import numpy as np
import pandas as pd
import cv2

AKAR = Path(__file__).resolve().parents[2]
FOLDER_KAMERA = Path(
    r"D:\deep learning\capstone_data\sesi-20261113-104245\kamera"
)
FILE_LABEL = AKAR / "data" / "label.csv"
FILE_INDEX = AKAR / "data" / "kamera_index.csv"

X1, Y1, X2, Y2 = 155, 180, 410, 432
JUMLAH_FRAME = 10
BUANG_DETIK_AWAL = 1.0
UKURAN = (96, 96)


def buat_dataset():
    label = pd.read_csv(FILE_LABEL)
    indeks = pd.read_csv(FILE_INDEX)
    indeks = indeks.sort_values("t_host").reset_index(drop=True)

    waktu = indeks["t_host"].to_numpy()
    berkas = indeks["berkas"].to_numpy()

    # Hitung jumlah sampel tanpa membaca seluruh gambar
    jumlah_sampel = 0
    rentang = []

    for _, kondisi in label.iterrows():
        awal = kondisi["t_mulai_host"] + BUANG_DETIK_AWAL
        akhir = kondisi["t_selesai_host"]

        kiri = np.searchsorted(waktu, awal, side="left")
        kanan = np.searchsorted(waktu, akhir, side="right")

        jumlah_frame = kanan - kiri
        jumlah_kelompok = jumlah_frame // JUMLAH_FRAME

        rentang.append((kiri, kanan, jumlah_kelompok))
        jumlah_sampel += jumlah_kelompok

    folder = AKAR / "data" / "processed"
    folder.mkdir(parents=True, exist_ok=True)

    bentuk = (int(jumlah_sampel), JUMLAH_FRAME, 96, 96, 3)

    print("Jumlah sampel:", jumlah_sampel)
    print("Menyiapkan file X_video.npy...", flush=True)

    X = np.lib.format.open_memmap(
        folder / "X_video.npy",
        mode="w+",
        dtype=np.uint8,
        shape=bentuk,
    )

    y = np.empty(jumlah_sampel, dtype=np.float32)
    grup = np.empty(jumlah_sampel, dtype=np.int64)

    nomor_sampel = 0

    for nomor, (_, kondisi) in enumerate(label.iterrows()):
        kiri, kanan, jumlah_kelompok = rentang[nomor]
        nama_frame = berkas[kiri:kanan]

        batch_frame = []

        for nama in nama_frame:
            path = FOLDER_KAMERA / nama
            gambar = cv2.imread(str(path))

            if gambar is None:
                raise FileNotFoundError(
                    f"Gambar tidak terbaca: {path}"
                )

            crop = gambar[Y1:Y2, X1:X2]
            crop = cv2.resize(crop, UKURAN)
            crop = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)

            batch_frame.append(crop)

            if len(batch_frame) == JUMLAH_FRAME:
                X[nomor_sampel] = np.stack(batch_frame)
                y[nomor_sampel] = float(kondisi["kipas"])
                grup[nomor_sampel] = int(kondisi["ulangan"])

                nomor_sampel += 1
                batch_frame = []

        if (nomor + 1) % 10 == 0 or nomor + 1 == len(label):
            print(
                f"Memproses kondisi: {nomor + 1}/{len(label)}"
                f" | Sampel: {nomor_sampel}/{jumlah_sampel}",
                flush=True,
            )

    X.flush()

    np.save(folder / "y_video.npy", y)
    np.save(folder / "ulangan_video.npy", grup)

    del X

    print("\nDataset berhasil dibuat!")
    print("Bentuk X:", bentuk)
    print("Bentuk y:", y.shape)
    print("Jumlah ulangan:", len(np.unique(grup)))
    print("Distribusi PWM:")
    print(pd.Series(y).value_counts().sort_index())
    print("Lokasi:", folder)


if __name__ == "__main__":
    buat_dataset()
