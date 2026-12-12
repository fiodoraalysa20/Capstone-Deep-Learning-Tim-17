import numpy as np
from PIL import Image, ImageDraw

from src.common import manifest
from src.protokol import data


def test_crop_frame_uses_fan_roi(tmp_path):
    image = Image.new("L", (640, 480), color=0)
    draw = ImageDraw.Draw(image)
    y1, x1, y2, x2 = data.ROI_KIPAS
    draw.rectangle((x1, y1, x2 - 1, y2 - 1), fill=128)
    path = tmp_path / "frame.png"
    image.save(path)

    frame = data._baca_dan_potong_frame(path)

    assert frame.shape == (64, 64)
    assert np.allclose(frame, 128 / 255.0)


def test_split_keeps_repeats_disjoint():
    groups = np.repeat(np.arange(40, dtype=np.int64), 3)

    train_idx, val_idx, test_idx = data._pisah_per_ulangan(groups)

    train_groups = set(groups[train_idx])
    val_groups = set(groups[val_idx])
    test_groups = set(groups[test_idx])
    assert train_groups.isdisjoint(val_groups)
    assert train_groups.isdisjoint(test_groups)
    assert val_groups.isdisjoint(test_groups)


def test_manifest_session_path_resolves_without_copying_data(tmp_path, monkeypatch):
    session_name = "sesi-20261120-095538"
    session = tmp_path / "data" / session_name
    (session / "kamera").mkdir(parents=True)
    (session / "aktuator.csv").write_text("t_host,nilai\n", encoding="utf-8")
    (session / "kamera" / "frame.jpg").write_bytes(b"frame")
    monkeypatch.setattr(manifest, "AKAR", tmp_path)
    monkeypatch.setattr(manifest, "baca", lambda: {"sesi": session_name})

    assert data._direktori_data() == session
    assert manifest._jalur_data("data/kamera/frame.jpg", manifest.baca()) == (
        session / "kamera" / "frame.jpg"
    )
