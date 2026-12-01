"""
tests.test_print_photos
=========================

Photos of his prints edited for a listing (core/print_photos.py; Jarvis round 21): the colour cast taken out, the
levels stretched, cropped square, never enlarged and at most 2000 pixels; a finished print's kept picture made a
listing photo in his prints folder on his press, never over an earlier one; something that isn't a picture refused.
"""

from __future__ import annotations

import io
from types import SimpleNamespace as E

import pytest
from PIL import Image

from core import print_photos


def _jpeg(size, colour) -> bytes:
    """A plain picture of one colour."""
    out = io.BytesIO()
    Image.new("RGB", size, colour).save(out, "JPEG")
    return out.getvalue()


def test_the_edit_takes_out_a_colour_cast_crops_square_and_never_enlarges():
    warm = Image.new("RGB", (1280, 720), (200, 140, 90))
    for x in range(400, 880):  # a gray part in the middle, under a warm light
        for y in range(200, 520, 4):
            warm.putpixel((x, y), (150, 110, 80))
    out = io.BytesIO()
    warm.save(out, "JPEG")
    got = Image.open(io.BytesIO(print_photos.edit(out.getvalue())))
    assert got.size == (720, 720)  # square, and a small camera's picture never blown up
    r, g, b = (sum(i * n for i, n in enumerate(band.histogram())) / (720 * 720) for band in got.split())
    assert max(r, g, b) - min(r, g, b) < 20  # the cast gone: the channels' averages close together
    big = Image.open(io.BytesIO(print_photos.edit(_jpeg((4000, 3000), (120, 120, 120)))))
    assert big.size == (2000, 2000)
    with pytest.raises(ValueError, match="isn't a picture"):
        print_photos.edit(b"not a picture")


def test_a_finished_prints_picture_is_made_a_listing_photo_never_over_an_earlier_one(tmp_path, monkeypatch):
    frames = tmp_path / "printer"
    frames.mkdir()
    (frames / "20261130-140500-finished.jpg").write_bytes(_jpeg((640, 480), (90, 100, 140)))
    (frames / "20261130-120000-failed.jpg").write_bytes(_jpeg((640, 480), (0, 0, 0)))
    monkeypatch.setattr("core.printer.snapshot_path", lambda context: frames / "latest.jpg")
    monkeypatch.setattr("core.printer.prints_folder", lambda context: tmp_path / "prints")
    context = E()
    assert print_photos.finished(context) == [{"frame": "20261130-140500-finished.jpg", "when": "2026-11-30 14:05"}]
    said = print_photos.make(context)
    assert said.startswith("Made a listing photo from the print finished 2026-11-30")
    print_photos.make(context, "20261130-140500-finished.jpg")
    made = sorted(p.name for p in (tmp_path / "prints" / "photos").iterdir())
    assert made == ["20261130-140500-listing-2.jpg", "20261130-140500-listing.jpg"]
    with pytest.raises(ValueError, match="isn't kept"):
        print_photos.make(context, "../secrets.jpg")
