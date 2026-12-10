"""The photo studio (core/photo_studio.py): a product photo made into square, 4:5, cutout and preview files, with every
adjustment bounded and logged (the honesty rule), and background removal degrading clearly when rembg isn't
installed. Synthetic photos made with Pillow; rembg stood in for by a fake module."""

import json
import sys
import types
from pathlib import Path

import pytest
from PIL import Image

from core import photo_studio


def make_photo(path: Path, background=(205, 185, 150), item=(90, 60, 40), size=(600, 400)) -> Path:
    """A synthetic product photo: a warm-cast backdrop with a darker block (the item) in it."""
    image = Image.new("RGB", size, background)
    for x in range(200, 420):
        for y in range(120, 300):
            image.putpixel((x, y), item)
    image.save(path, quality=95)
    return path


@pytest.fixture
def no_rembg(monkeypatch):
    """rembg made unimportable, whatever is installed."""
    monkeypatch.setitem(sys.modules, "rembg", None)


@pytest.fixture
def fake_rembg(monkeypatch):
    """A stand-in rembg whose remove() keeps the block and makes the rest transparent."""
    module = types.ModuleType("rembg")

    def remove(image):
        """The block opaque, the backdrop transparent."""
        out = image.convert("RGBA")
        alpha = Image.new("L", image.size, 0)
        for x in range(200, 420):
            for y in range(120, 300):
                alpha.putpixel((x, y), 255)
        out.putalpha(alpha)
        return out

    module.remove = remove
    monkeypatch.setitem(sys.modules, "rembg", module)


def test_without_rembg_the_real_background_is_kept_and_said(tmp_path, no_rembg):
    photo = make_photo(tmp_path / "Walnut Board.jpg")
    done = photo_studio.process(photo, tmp_path / "data")
    files = done["files"]
    assert Path(files["square"]).is_file() and Path(files["portrait"]).is_file()
    assert Image.open(files["square"]).size == photo_studio.SQUARE
    assert Image.open(files["portrait"]).size == photo_studio.PORTRAIT
    assert files["cutout"] == "" and Path(files["preview"]).is_file() and Path(files["original"]).is_file()
    assert "rembg" in done["said"] and done["missing"] == [photo_studio.REMBG_MISSING]
    assert "real background kept" in done["summary"]
    assert Path(done["folder"]).parent == tmp_path / "data" / photo_studio.FOLDER
    kept = json.loads(Path(files["edits"]).read_text(encoding="utf-8"))
    assert kept["edits"] == done["edits"] and kept["summary"] == done["summary"]


def test_every_output_log_stays_inside_the_honesty_limits(tmp_path, no_rembg):
    photo = make_photo(tmp_path / "blue.jpg", background=(120, 140, 240), item=(20, 30, 90))
    done = photo_studio.process(photo, tmp_path / "data")
    assert photo_studio.check(done["edits"]) == []
    balance = next(e for e in done["edits"] if e["step"] == "white_balance")
    assert all(abs(g - 1) <= photo_studio.WB_MAX + 1e-6 for g in balance["amount"].values())
    saturation = next(e for e in done["edits"] if e["step"] == "saturation")
    assert saturation["amount"]["factor"] == 1.0
    sharpen = next(e for e in done["edits"] if e["step"] == "sharpen")
    assert sharpen["amount"]["percent"] <= photo_studio.SHARPEN_MAX_PERCENT


def test_the_check_refuses_retouching_and_boosts():
    assert photo_studio.check([{"step": "smooth", "amount": {}}])
    assert photo_studio.check([{"step": "saturation", "amount": {"factor": 1.3}}])
    assert photo_studio.check([{"step": "white_balance", "amount": {"red": 1.5, "green": 1, "blue": 1}}])
    assert photo_studio.check([{"step": "levels", "amount": {"gain": 2.0, "black_point": 0}}])
    assert photo_studio.check([{"step": "sharpen", "amount": {"percent": 200}}])
    assert photo_studio.check([{"step": "frame", "amount": {"margin": 0.08}}]) == []


def test_with_background_removal_a_cutout_and_white_background_are_made(tmp_path, fake_rembg):
    photo = make_photo(tmp_path / "bowl.jpg")
    done = photo_studio.process(photo, tmp_path / "data", {"background": "white"})
    assert done["missing"] == [] and "background removed" in done["summary"]
    cutout = Image.open(done["files"]["cutout"])
    assert cutout.mode == "RGBA" and cutout.size == (220, 180)
    square = Image.open(done["files"]["square"]).convert("RGB")
    assert square.getpixel((5, 5)) == (255, 255, 255)
    assert square.getpixel((1000, 1000)) != (255, 255, 255)  # the item, centred


def test_a_transparent_background_gives_png_with_clear_corners(tmp_path, fake_rembg):
    photo = make_photo(tmp_path / "box.jpg")
    done = photo_studio.process(photo, tmp_path / "data", {"background": "transparent"})
    square = Image.open(done["files"]["square"])
    assert done["files"]["square"].endswith(".png") and square.mode == "RGBA"
    assert square.getpixel((3, 3))[3] == 0 and square.getpixel((1000, 1000))[3] == 255


def test_his_logo_goes_in_a_corner_and_is_logged(tmp_path, no_rembg):
    logo = tmp_path / "logo.png"
    Image.new("RGBA", (100, 50), (255, 0, 0, 255)).save(logo)
    done = photo_studio.process(make_photo(tmp_path / "sign.jpg"), tmp_path / "data", {"watermark": str(logo)})
    assert any(e["step"] == "watermark" for e in done["edits"])
    square = Image.open(done["files"]["square"]).convert("RGB")
    r, g, b = square.getpixel((square.width - 80, square.height - 70))
    assert r > g + 40  # the red logo, at its opacity


def test_a_missing_logo_is_said_not_fatal(tmp_path, no_rembg):
    done = photo_studio.process(make_photo(tmp_path / "a.jpg"), tmp_path / "data", {"watermark": str(tmp_path / "x.png")})
    assert any("logo" in m for m in done["missing"])


def test_a_file_that_isnt_a_photo_is_refused(tmp_path):
    bad = tmp_path / "notes.jpg"
    bad.write_text("not a picture")
    with pytest.raises(ValueError):
        photo_studio.process(bad, tmp_path / "data")
    with pytest.raises(ValueError):
        photo_studio.process(tmp_path / "gone.jpg", tmp_path / "data")


def test_options_are_held_to_their_ranges():
    got = photo_studio.options_with_defaults({"margin": 0.9, "background": "galaxy"})
    assert got["margin"] == photo_studio.MARGIN_RANGE[1] and got["background"] == "white"
