"""
core.print_photos
===================

Photos of his prints, edited for a listing (docs/future/JARVIS_BRAINSTORM.md round 21; Zac, 2026-11-30: "auto take
pictures of prints and any filters/edit and post"). The photo station on a Pi 5 is the next step (WAITING_ON 0zz4);
until then, the picture the printer's own camera keeps when a print finishes (core/printer.py, "...-finished.jpg")
is edited here the same way.

- **The edit** (`edit`, pure logic over the picture, Pillow): the colour cast taken out (gray world: each channel
  scaled so their averages match), the levels stretched together (the darkest and lightest 1% clipped, one stretch
  for all three channels so the colour stays right), cropped square on the
  middle (where the part sits on the plate), at most `SIZE` pixels a side (never enlarged: a small picture stays
  small rather than blurred), and lightly sharpened. Every number is here, never a filter guessed at.
- **His prints' pictures** (`finished`): the frames kept at each finished print, newest first.
- **Made for a listing** (`make`, the action `printphoto.edit`, his press): a frame edited and saved in his prints
  folder's `photos/`, never over an earlier one; he adds it to his listing or a post himself. Nothing is posted.
"""

from __future__ import annotations

import io
import re
from pathlib import Path
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

SIZE = 2000  # Etsy's suggested listing photo size, the longest side, in pixels
CLIP = 0.01  # the darkest and lightest share of pixels clipped when the levels are stretched
_FRAME = re.compile(r"^(\d{8})-(\d{6})-finished\.jpg$")


def edit(image: bytes) -> bytes:
    """Pure logic. The picture edited for a listing (see the module docstring), as a JPEG. ValueError for one that
    isn't a picture."""
    from PIL import Image, ImageFilter, ImageOps

    try:
        picture = Image.open(io.BytesIO(image))
        picture.load()
    except Exception as problem:  # noqa: BLE001 - anything Pillow can't open isn't a picture
        raise ValueError("That isn't a picture I can open.") from problem
    picture = ImageOps.exif_transpose(picture).convert("RGB")
    bands = picture.split()
    means = [max(1.0, sum(i * n for i, n in enumerate(b.histogram())) / max(1, b.width * b.height)) for b in bands]
    gray = sum(means) / 3
    picture = Image.merge("RGB", [b.point(lambda v, k=gray / m: min(255, int(v * k))) for b, m in zip(bands, means)])
    picture = ImageOps.autocontrast(picture, cutoff=CLIP * 100, preserve_tone=True)  # one stretch for all three
    side = min(picture.size)
    left, top = (picture.width - side) // 2, (picture.height - side) // 2
    picture = picture.crop((left, top, left + side, top + side))
    if side > SIZE:
        picture = picture.resize((SIZE, SIZE), Image.LANCZOS)
    picture = picture.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=3))
    out = io.BytesIO()
    picture.save(out, "JPEG", quality=92)
    return out.getvalue()


def _frames_dir(context) -> Path:
    """Where the printer keeps its frames (beside core/printer.snapshot_path's latest)."""
    from core.printer import snapshot_path

    return snapshot_path(context).parent


def finished(context, many: int = 10) -> list[dict]:
    """The frames kept at his finished prints, newest first: [{frame, when}] (`when` as "2026-11-30 14:05")."""
    folder = _frames_dir(context)
    if not folder.exists():
        return []
    out = []
    for path in sorted(folder.glob("*-finished.jpg"), key=lambda p: p.name, reverse=True)[:many]:
        found = _FRAME.match(path.name)
        if found:
            d, t = found.groups()
            out.append({"frame": path.name, "when": f"{d[:4]}-{d[4:6]}-{d[6:]} {t[:2]}:{t[2:4]}"})
    return out


def make(context, frame: str = "") -> str:
    """Edits a finished print's frame (the newest without one named) and saves it in his prints folder's `photos/`
    (never over an earlier one). ValueError when there's no such frame or it can't be read."""
    from core.printer import prints_folder

    kept = finished(context, many=30)
    if not kept:
        raise ValueError("No finished print's picture is kept yet: one is taken when a print finishes.")
    name = frame or kept[0]["frame"]
    if not _FRAME.match(name) or name not in {k["frame"] for k in kept}:
        raise ValueError("That print's picture isn't kept any more.")
    edited = edit((_frames_dir(context) / name).read_bytes())
    folder = prints_folder(context) / "photos"
    folder.mkdir(parents=True, exist_ok=True)
    stem = name.replace("-finished.jpg", "-listing")
    path, n = folder / f"{stem}.jpg", 2
    while path.exists():
        path, n = folder / f"{stem}-{n}.jpg", n + 1
    path.write_bytes(edited)
    return f"Made a listing photo from the print finished {name[:4]}-{name[4:6]}-{name[6:8]}: {path}. Add it to the " \
           "listing or a post when you're ready."


def _describe(context, params) -> str:
    """The approval sentence for printphoto.edit."""
    from core.actions import ActionError

    kept = finished(context, many=30)
    name = str((params or {}).get("frame") or (kept[0]["frame"] if kept else ""))
    if not name or name not in {k["frame"] for k in kept}:
        raise ActionError("No finished print's picture is kept yet: one is taken when a print finishes.")
    return "Make a listing photo from that print's picture (edited, saved in your prints folder)"


def _do(context, params) -> str:
    """Does printphoto.edit."""
    from core.actions import ActionError

    try:
        return make(context, str((params or {}).get("frame") or ""))
    except ValueError as problem:
        raise ActionError(str(problem)) from None


def _register() -> None:
    """Puts printphoto.edit on the action contract (core/actions.py imports this module)."""
    from core.actions import ACTION_TYPES, ActionType

    ACTION_TYPES["printphoto.edit"] = ActionType("printphoto.edit", "Make A Listing Photo",
                                                 {"frame": "a finished print's kept picture (the newest if none)"},
                                                 _describe, _do)


_register()


def newest(context) -> Optional[dict]:
    """The newest finished print's frame, or None."""
    kept = finished(context, many=1)
    return kept[0] if kept else None
