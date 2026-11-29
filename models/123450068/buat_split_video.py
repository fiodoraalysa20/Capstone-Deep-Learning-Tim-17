
from pathlib import Path
import numpy as np

AKAR = Path(__file__).resolve().parents[2]
FILE_DATA = AKAR / "data" / "processed" / "dataset_video.npz"
FOLDER = AKAR / "data" / "processed"

data = np.load(FILE_DATA)

ulangan = data["ulangan"]
target = data["y"]

grup_unik = np.unique(ulangan)

# Acak kelompok, bukan sampel individual
rng = np.random.default_rng(42)
grup_acak = rng.permutation(grup_unik)

grup_train = grup_acak[:14]
grup_val = grup_acak[14:17]
grup_test = grup_acak[17:20]

idx_train = np.where(np.isin(ulangan, grup_train))[0]
idx_val = np.where(np.isin(ulangan, grup_val))[0]
idx_test = np.where(np.isin(ulangan, grup_test))[0]

# Pastikan tidak ada kebocoran kelompok
assert len(set(grup_train) & set(grup_val)) == 0
assert len(set(grup_train) & set(grup_test)) == 0
assert len(set(grup_val) & set(grup_test)) == 0

np.savez(
    FOLDER / "split_video.npz",
    train_idx=idx_train,
    val_idx=idx_val,
    test_idx=idx_test,
    train_groups=grup_train,
    val_groups=grup_val,
    test_groups=grup_test,
)

print("Pembagian data berhasil!")
print("Train:", len(idx_train), "sampel | ulangan:", sorted(grup_train.tolist()))
print("Validation:", len(idx_val), "sampel | ulangan:", sorted(grup_val.tolist()))
print("Test:", len(idx_test), "sampel | ulangan:", sorted(grup_test.tolist()))

for nama, idx in [
    ("Train", idx_train),
    ("Validation", idx_val),
    ("Test", idx_test),
]:
    print("\nDistribusi PWM", nama)
    nilai, jumlah = np.unique(target[idx], return_counts=True)
    print(dict(zip(nilai.tolist(), jumlah.tolist())))

print("\nFile tersimpan:", FOLDER / "split_video.npz")
