from pathlib import Path
import numpy as np
import pandas as pd

from sklearn.ensemble import (
    ExtraTreesRegressor,
    RandomForestRegressor,
    GradientBoostingRegressor,
)
from sklearn.svm import SVR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.dummy import DummyRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "processed"

FILE_X = DATA / "X_video.npy"
FILE_Y = DATA / "y_video.npy"
FILE_GRUP = DATA / "ulangan_video.npy"
FILE_SPLIT = DATA / "split_video.npz"


def ekstrak_fitur(video):
    """
    Fitur dari satu sampel video:
    - Mean dan standar deviasi RGB setiap frame
    - Rata-rata grayscale pada grid spasial 4x4 setiap frame
    - Mean dan standar deviasi perubahan antar-frame
    """
    frame = video.astype(np.float32) / 255.0

    # Statistik RGB tiap frame: 10 x 3 x 2 = 60 fitur
    statistik_rgb = np.stack(
        [
            frame.mean(axis=(1, 2)),
            frame.std(axis=(1, 2)),
        ],
        axis=-1,
    ).reshape(-1)

    # Rata-rata grayscale pada 16 area setiap frame: 160 fitur
    gray = (
        0.299 * frame[..., 0]
        + 0.587 * frame[..., 1]
        + 0.114 * frame[..., 2]
    )

    grid = gray.reshape(10, 4, 24, 4, 24)
    fitur_grid = grid.mean(axis=(2, 4)).reshape(-1)

    # Perubahan antar-frame: 9 x 3 x 2 = 54 fitur
    selisih = np.diff(frame, axis=0)
    fitur_temporal = np.stack(
        [
            selisih.mean(axis=(1, 2)),
            selisih.std(axis=(1, 2)),
        ],
        axis=-1,
    ).reshape(-1)

    return np.concatenate(
        [statistik_rgb, fitur_grid, fitur_temporal]
    ).astype(np.float32)


def hitung_metrik(y_asli, prediksi):
    return {
        "MAE": mean_absolute_error(y_asli, prediksi),
        "RMSE": np.sqrt(mean_squared_error(y_asli, prediksi)),
        "R2": r2_score(y_asli, prediksi),
    }


def main():
    print("Memuat dataset...", flush=True)

    X = np.load(FILE_X, mmap_mode="r")
    y = np.load(FILE_Y)
    grup = np.load(FILE_GRUP)

    with np.load(FILE_SPLIT) as split:
        idx_train = split["train_idx"]
        idx_val = split["val_idx"]
        idx_test = split["test_idx"]

    # Pemeriksaan konsistensi
    assert len(X) == len(y) == len(grup)
    assert len(np.unique(np.concatenate(
        [idx_train, idx_val, idx_test]
    ))) == len(X)

    assert not set(grup[idx_train]) & set(grup[idx_val])
    assert not set(grup[idx_train]) & set(grup[idx_test])
    assert not set(grup[idx_val]) & set(grup[idx_test])

    print("Shape video:", X.shape)
    print("Train:", len(idx_train))
    print("Validation:", len(idx_val))
    print("Test:", len(idx_test))

    # Ekstraksi fitur satu sampel demi satu sampel
    file_fitur = DATA / "fitur_video_ml.npy"
    F = np.lib.format.open_memmap(
        file_fitur,
        mode="w+",
        dtype=np.float32,
        shape=(len(X), 274),
    )

    print("\nMengekstrak fitur video...", flush=True)

    for i in range(len(X)):
        F[i] = ekstrak_fitur(X[i])

        if (i + 1) % 100 == 0 or i + 1 == len(X):
            print(f"Fitur: {i + 1}/{len(X)}", flush=True)

    F.flush()

    # Model dan parameter ditetapkan sebelum melihat hasil test
    model = {
        "Extra Trees": ExtraTreesRegressor(
            n_estimators=300,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
        ),
        "Random Forest": RandomForestRegressor(
            n_estimators=300,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
        ),
        "SVR RBF": make_pipeline(
            StandardScaler(),
            SVR(kernel="rbf", C=10, epsilon=5),
        ),
        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=150,
            learning_rate=0.03,
            max_depth=2,
            loss="huber",
            random_state=42,
        ),
        "Baseline Mean": DummyRegressor(strategy="mean"),
    }

    hasil = []

    X_train = F[idx_train]
    X_val = F[idx_val]

    print("\nMelatih dan mengevaluasi model pada validation...",
          flush=True)

    for nama, estimator in model.items():
        print(f"\nMelatih {nama}...", flush=True)

        estimator.fit(X_train, y[idx_train])
        prediksi = estimator.predict(X_val)
        metrik = hitung_metrik(y[idx_val], prediksi)

        hasil.append({
            "Model": nama,
            **metrik,
        })

        print(
            f"MAE={metrik['MAE']:.4f} | "
            f"RMSE={metrik['RMSE']:.4f} | "
            f"R2={metrik['R2']:.4f}",
            flush=True,
        )

    tabel = pd.DataFrame(hasil).sort_values(
        "RMSE"
    ).reset_index(drop=True)

    file_hasil = ROOT / "results" / "123450068"
    file_hasil.mkdir(parents=True, exist_ok=True)

    tabel.to_csv(
        file_hasil / "perbandingan_model_ml_validation.csv",
        index=False,
    )

    print("\n=== PERINGKAT VALIDATION ===")
    print(tabel.to_string(index=False))

    # Pilih model berdasarkan RMSE validation saja
    pemenang = tabel.iloc[0]["Model"]
    print(f"\nModel terpilih berdasarkan validation: {pemenang}")

    # Latih ulang model terpilih dengan train + validation
    idx_train_val = np.concatenate([idx_train, idx_val])
    model_terpilih = model[pemenang]

    model_terpilih.fit(F[idx_train_val], y[idx_train_val])
    prediksi_test = model_terpilih.predict(F[idx_test])
    metrik_test = hitung_metrik(y[idx_test], prediksi_test)

    print("\n=== HASIL TEST MODEL TERPILIH ===")
    for nama, nilai in metrik_test.items():
        print(f"{nama}: {nilai:.4f}")

    pd.DataFrame([{
        "Model": pemenang,
        **metrik_test,
    }]).to_csv(
        file_hasil / "model_ml_test_terpilih.csv",
        index=False,
    )

    print("\nFile hasil disimpan di:", file_hasil)


if __name__ == "__main__":
    main()
PYsdf
cat > models/123450068/bandingkan_model_ml.py <<'PY'
from pathlib import Path
import numpy as np
import pandas as pd

from sklearn.ensemble import (
    ExtraTreesRegressor,
    RandomForestRegressor,
    GradientBoostingRegressor,
)
from sklearn.svm import SVR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.dummy import DummyRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "processed"

FILE_X = DATA / "X_video.npy"
FILE_Y = DATA / "y_video.npy"
FILE_GRUP = DATA / "ulangan_video.npy"
FILE_SPLIT = DATA / "split_video.npz"


def ekstrak_fitur(video):
    """
    Fitur dari satu sampel video:
    - Mean dan standar deviasi RGB setiap frame
    - Rata-rata grayscale pada grid spasial 4x4 setiap frame
    - Mean dan standar deviasi perubahan antar-frame
    """
    frame = video.astype(np.float32) / 255.0

    # Statistik RGB tiap frame: 10 x 3 x 2 = 60 fitur
    statistik_rgb = np.stack(
        [
            frame.mean(axis=(1, 2)),
            frame.std(axis=(1, 2)),
        ],
        axis=-1,
    ).reshape(-1)

    # Rata-rata grayscale pada 16 area setiap frame: 160 fitur
    gray = (
        0.299 * frame[..., 0]
        + 0.587 * frame[..., 1]
        + 0.114 * frame[..., 2]
    )

    grid = gray.reshape(10, 4, 24, 4, 24)
    fitur_grid = grid.mean(axis=(2, 4)).reshape(-1)

    # Perubahan antar-frame: 9 x 3 x 2 = 54 fitur
    selisih = np.diff(frame, axis=0)
    fitur_temporal = np.stack(
        [
            selisih.mean(axis=(1, 2)),
            selisih.std(axis=(1, 2)),
        ],
        axis=-1,
    ).reshape(-1)

    return np.concatenate(
        [statistik_rgb, fitur_grid, fitur_temporal]
    ).astype(np.float32)


def hitung_metrik(y_asli, prediksi):
    return {
        "MAE": mean_absolute_error(y_asli, prediksi),
        "RMSE": np.sqrt(mean_squared_error(y_asli, prediksi)),
        "R2": r2_score(y_asli, prediksi),
    }


def main():
    print("Memuat dataset...", flush=True)

    X = np.load(FILE_X, mmap_mode="r")
    y = np.load(FILE_Y)
    grup = np.load(FILE_GRUP)

    with np.load(FILE_SPLIT) as split:
        idx_train = split["train_idx"]
        idx_val = split["val_idx"]
        idx_test = split["test_idx"]

    # Pemeriksaan konsistensi
    assert len(X) == len(y) == len(grup)
    assert len(np.unique(np.concatenate(
        [idx_train, idx_val, idx_test]
    ))) == len(X)

    assert not set(grup[idx_train]) & set(grup[idx_val])
    assert not set(grup[idx_train]) & set(grup[idx_test])
    assert not set(grup[idx_val]) & set(grup[idx_test])

    print("Shape video:", X.shape)
    print("Train:", len(idx_train))
    print("Validation:", len(idx_val))
    print("Test:", len(idx_test))

    # Ekstraksi fitur satu sampel demi satu sampel
    file_fitur = DATA / "fitur_video_ml.npy"
    F = np.lib.format.open_memmap(
        file_fitur,
        mode="w+",
        dtype=np.float32,
        shape=(len(X), 274),
    )

    print("\nMengekstrak fitur video...", flush=True)

    for i in range(len(X)):
        F[i] = ekstrak_fitur(X[i])

        if (i + 1) % 100 == 0 or i + 1 == len(X):
            print(f"Fitur: {i + 1}/{len(X)}", flush=True)

    F.flush()

    # Model dan parameter ditetapkan sebelum melihat hasil test
    model = {
        "Extra Trees": ExtraTreesRegressor(
            n_estimators=300,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
        ),
        "Random Forest": RandomForestRegressor(
            n_estimators=300,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
        ),
        "SVR RBF": make_pipeline(
            StandardScaler(),
            SVR(kernel="rbf", C=10, epsilon=5),
        ),
        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=150,
            learning_rate=0.03,
            max_depth=2,
            loss="huber",
            random_state=42,
        ),
        "Baseline Mean": DummyRegressor(strategy="mean"),
    }

    hasil = []

    X_train = F[idx_train]
    X_val = F[idx_val]

    print("\nMelatih dan mengevaluasi model pada validation...",
          flush=True)

    for nama, estimator in model.items():
        print(f"\nMelatih {nama}...", flush=True)

        estimator.fit(X_train, y[idx_train])
        prediksi = estimator.predict(X_val)
        metrik = hitung_metrik(y[idx_val], prediksi)

        hasil.append({
            "Model": nama,
            **metrik,
        })

        print(
            f"MAE={metrik['MAE']:.4f} | "
            f"RMSE={metrik['RMSE']:.4f} | "
            f"R2={metrik['R2']:.4f}",
            flush=True,
        )

    tabel = pd.DataFrame(hasil).sort_values(
        "RMSE"
    ).reset_index(drop=True)

    file_hasil = ROOT / "results" / "123450068"
    file_hasil.mkdir(parents=True, exist_ok=True)

    tabel.to_csv(
        file_hasil / "perbandingan_model_ml_validation.csv",
        index=False,
    )

    print("\n=== PERINGKAT VALIDATION ===")
    print(tabel.to_string(index=False))

    # Pilih model berdasarkan RMSE validation saja
    pemenang = tabel.iloc[0]["Model"]
    print(f"\nModel terpilih berdasarkan validation: {pemenang}")

    # Latih ulang model terpilih dengan train + validation
    idx_train_val = np.concatenate([idx_train, idx_val])
    model_terpilih = model[pemenang]

    model_terpilih.fit(F[idx_train_val], y[idx_train_val])
    prediksi_test = model_terpilih.predict(F[idx_test])
    metrik_test = hitung_metrik(y[idx_test], prediksi_test)

    print("\n=== HASIL TEST MODEL TERPILIH ===")
    for nama, nilai in metrik_test.items():
        print(f"{nama}: {nilai:.4f}")

    pd.DataFrame([{
        "Model": pemenang,
        **metrik_test,
    }]).to_csv(
        file_hasil / "model_ml_test_terpilih.csv",
        index=False,
    )

    print("\nFile hasil disimpan di:", file_hasil)


if __name__ == "__main__":
    main()
