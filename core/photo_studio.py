"""
core.photo_studio
===================

His product photos made into honest stock photos for his sales channels (docs/future/MAKER_BUSINESS_OS_PLAN.md): a
photo he sends becomes a square 1:1 (Etsy, Instagram), a 4:5 portrait (Instagram's feed), a transparent PNG cutout
(when background removal is installed), and a side-by-side before/after preview for his approval, all kept in one
folder under `data_dir` (`studio_media/<name>-<when>/`) beside a copy of the photo he sent.

**THE HONESTY RULE (enforced here, in code).** A buyer must get the thing in the photo. So this module never
exaggerates the item: no saturation boost beyond neutral, no smoothing or retouching of defects, no reshaping or
warping, no added objects, no generative fill. The only changes it makes are the ones a careful photographer makes to
show the true colour and light:

- background removal to white or transparent (`rembg`, when installed: the item's own pixels are kept exactly; without
  it the real background is kept and the log says so);
- white balance (gray-world over the item, or white-patch from the brightest pixels): each channel's gain clamped to
  `WB_MAX` either way, so a colour cast is neutralised, never a colour invented;
- levels (auto exposure): the darkest and brightest `LEVELS_CLIP` percent stretched toward black and white, the
  stretch clamped to `LEVELS_MAX_GAIN` and the shift to `LEVELS_MAX_SHIFT`;
- a mild unsharp mask, fixed at `SHARPEN` (never more than `SHARPEN_MAX_PERCENT`), to undo the softness of a phone
  lens, never to hide a flaw;
- the item centred on its canvas with a consistent margin (`MARGIN`, clamped to `MARGIN_RANGE`): a crop and pad, no
  resampling beyond a uniform scale;
- optionally his own small logo in a corner (`WATERMARK_MAX` of the width), from a file he chose.

Every adjustment is recorded with its amount in an edit log saved with the output (`edits.json`): what was changed and
by how much, and a one-line summary a listing can carry ("background removed, light balanced"). `check(edits)` proves a
log stays inside the limits; a test runs it on every output.

`process(path, data_dir, options)` does all of it and returns a result dict (folder, files, edits, summary, said, and
what's missing). Pillow and numpy do the work; rembg is imported only when it's asked for, and when it isn't installed
MIA says what's missing and what still works (everything but the cutout and the clean background).
"""

from __future__ import annotations

import json
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional

from core.atomic_write import atomic_write_text
from core.logger import get_logger

log = get_logger(__name__)

# The limits: every adjustment is clamped to these (the honesty rule). Changing one is a decision, not a tweak.
WB_MAX = 0.15  # a channel's white-balance gain stays within 1 +/- this
LEVELS_CLIP = 0.5  # percent of pixels at each end taken as the black and white points
LEVELS_MAX_GAIN = 1.25  # the levels stretch never more than this
LEVELS_MAX_SHIFT = 20  # the black point never moves more than this many of 255 levels
SHARPEN = {"radius": 1.2, "percent": 40, "threshold": 3}  # a mild unsharp mask
SHARPEN_MAX_PERCENT = 60
SATURATION = 1.0  # never changed: here so the log can say so, and a test can hold it to neutral
MARGIN = 0.08  # the space around the item, a fraction of the canvas's shorter side
MARGIN_RANGE = (0.03, 0.2)
WATERMARK_MAX = 0.12  # his logo at most this fraction of the canvas's width
WATERMARK_OPACITY = 0.6
MAX_SIDE = 3000  # a bigger photo is scaled down first (uniformly) so the work stays quick
SQUARE = (2000, 2000)  # Etsy recommends 2000 px on the shortest side; Instagram takes 1080 and up
PORTRAIT = (1600, 2000)  # 4:5, Instagram's tallest feed shape
PREVIEW_HEIGHT = 800
FOLDER = "studio_media"
PHOTO_TYPES = (".jpg", ".jpeg", ".png", ".webp", ".heic", ".bmp", ".tif", ".tiff")
REMBG_MISSING = ("Background removal isn't installed (pip install rembg): I kept the real background and made no "
                 "cutout. The colour, light, framing and sharpening still work.")

DEFAULTS = {"background": "white", "white_balance": "gray_world", "levels": True, "sharpen": True,
            "margin": MARGIN, "watermark": ""}


def _clamp(value: float, low: float, high: float) -> float:
    """Pure logic. `value` held between `low` and `high`."""
    return max(low, min(high, value))


def _slug(text: str) -> str:
    """Pure logic. A file name's stem made safe for a folder name ("Walnut Board (2)" is "walnut-board-2")."""
    out = re.sub(r"[^a-z0-9]+", "-", str(text or "").lower()).strip("-")
    return out[:40] or "photo"


def options_with_defaults(options: Optional[dict]) -> dict:
    """Pure logic. The options asked for over the defaults, each held to what it may be (an unknown background is
    white; the margin within `MARGIN_RANGE`)."""
    got = {**DEFAULTS, **{k: v for k, v in (options or {}).items() if v is not None}}
    if got["background"] not in ("white", "transparent", "keep"):
        got["background"] = "white"
    if got["white_balance"] not in ("gray_world", "white_patch", "off", False):
        got["white_balance"] = "gray_world"
    try:
        got["margin"] = _clamp(float(got["margin"]), *MARGIN_RANGE)
    except (TypeError, ValueError):
        got["margin"] = MARGIN
    return got


# ------------------------------------------------------------------ the steps (each returns the image and its log)


def _open(path: Path):
    """The photo, turned upright by its camera's orientation tag, as RGB; ValueError for one that isn't a photo."""
    from PIL import Image, ImageOps, UnidentifiedImageError

    try:
        image = Image.open(path)
        image.load()
    except (UnidentifiedImageError, OSError):
        raise ValueError("That file isn't a photo I can open.") from None
    turned = image.getexif().get(0x0112, 1) not in (0, 1)  # the camera's orientation tag says it was turned
    upright = ImageOps.exif_transpose(image)
    return upright.convert("RGB"), turned


def _shrink(image):
    """A photo bigger than `MAX_SIDE` scaled down uniformly (its shape kept), with the scale."""
    from PIL import Image

    side = max(image.size)
    if side <= MAX_SIDE:
        return image, 1.0
    scale = MAX_SIDE / side
    return image.resize((round(image.width * scale), round(image.height * scale)), Image.LANCZOS), scale


def remove_background(image) -> tuple:
    """(the item as RGBA with its background transparent, None) through rembg; (None, what's missing) when rembg isn't
    installed or fails. The item's own pixels are never changed: only the alpha is rembg's."""
    try:
        from rembg import remove  # optional: pip install rembg
    except ImportError:
        return None, REMBG_MISSING
    try:
        cut = remove(image.convert("RGB"))
        cut = cut.convert("RGBA")
    except Exception:  # noqa: BLE001 - a model that won't run is said, and the photo still made
        log.exception("Background removal failed")
        return None, "Background removal failed on this photo: I kept the real background."
    alpha = cut.getchannel("A")
    out = image.convert("RGBA")
    out.putalpha(alpha)  # his pixels, rembg's mask: nothing repainted
    return out, None


def white_balance(rgb, mask=None, how: str = "gray_world") -> tuple:
    """The colour cast neutralised: gray-world (the item's mean made neutral) or white-patch (its brightest pixels made
    white), each channel's gain clamped to 1 +/- `WB_MAX`. Returns (image, log entry or None)."""
    import numpy as np
    from PIL import Image

    if how in ("off", False):
        return rgb, None
    a = np.asarray(rgb, dtype=np.float32)
    pixels = a.reshape(-1, 3)
    if mask is not None:
        m = np.asarray(mask, dtype=np.uint8).reshape(-1) > 128
        if m.sum() > 100:
            pixels = pixels[m]
    if how == "white_patch":
        lum = pixels.mean(axis=1)
        top = pixels[lum >= np.percentile(lum, 99)]
        ref = top.mean(axis=0) if len(top) else pixels.mean(axis=0)
        target = float(ref.max())
    else:
        ref = pixels.mean(axis=0)
        target = float(ref.mean())
    gains = [_clamp(target / float(c) if c > 1 else 1.0, 1 - WB_MAX, 1 + WB_MAX) for c in ref]
    if all(abs(g - 1) < 0.005 for g in gains):
        return rgb, None
    out = np.clip(a * np.array(gains, dtype=np.float32), 0, 255).astype(np.uint8)
    entry = {"step": "white_balance", "what": f"light balanced ({'gray-world' if how != 'white_patch' else 'white-patch'})",
             "amount": {"red": round(gains[0], 3), "green": round(gains[1], 3), "blue": round(gains[2], 3)},
             "limit": f"each channel within {1 - WB_MAX:.2f}-{1 + WB_MAX:.2f}"}
    return Image.fromarray(out, "RGB"), entry


def levels(rgb, mask=None) -> tuple:
    """Auto exposure: the darkest and brightest `LEVELS_CLIP` percent of the item stretched toward black and white, the
    same for every channel (so no colour shifts), the stretch clamped to `LEVELS_MAX_GAIN` and the black point's move
    to `LEVELS_MAX_SHIFT`. Returns (image, log entry or None)."""
    import numpy as np
    from PIL import Image

    a = np.asarray(rgb, dtype=np.float32)
    lum = a.mean(axis=2).reshape(-1)
    if mask is not None:
        m = np.asarray(mask, dtype=np.uint8).reshape(-1) > 128
        if m.sum() > 100:
            lum = lum[m]
    low, high = float(np.percentile(lum, LEVELS_CLIP)), float(np.percentile(lum, 100 - LEVELS_CLIP))
    low = _clamp(low, 0, LEVELS_MAX_SHIFT)
    if high - low < 10:
        return rgb, None
    gain = _clamp(255.0 / (high - low), 1.0 / LEVELS_MAX_GAIN, LEVELS_MAX_GAIN)
    if abs(gain - 1) < 0.01 and low < 1:
        return rgb, None
    out = np.clip((a - low) * gain, 0, 255).astype(np.uint8)
    entry = {"step": "levels", "what": "exposure evened (levels)",
             "amount": {"black_point": round(low, 1), "gain": round(gain, 3)},
             "limit": f"gain within {1 / LEVELS_MAX_GAIN:.2f}-{LEVELS_MAX_GAIN:.2f}, black point at most "
                      f"{LEVELS_MAX_SHIFT}"}
    return Image.fromarray(out, "RGB"), entry


def sharpen(rgb) -> tuple:
    """A mild unsharp mask (`SHARPEN`, its strength never past `SHARPEN_MAX_PERCENT`). Returns (image, log entry)."""
    from PIL import ImageFilter

    percent = int(_clamp(SHARPEN["percent"], 0, SHARPEN_MAX_PERCENT))
    out = rgb.filter(ImageFilter.UnsharpMask(radius=SHARPEN["radius"], percent=percent,
                                             threshold=SHARPEN["threshold"]))
    return out, {"step": "sharpen", "what": "mildly sharpened", "amount": {"radius": SHARPEN["radius"],
                                                                            "percent": percent,
                                                                            "threshold": SHARPEN["threshold"]},
                 "limit": f"percent at most {SHARPEN_MAX_PERCENT}"}


def _border_colour(rgb) -> tuple:
    """The median colour of the photo's outer edge: the padding for a photo whose real background is kept, so the pad
    reads as more of the same backdrop, not a new one."""
    import numpy as np

    a = np.asarray(rgb)
    edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    return tuple(int(v) for v in np.median(edge, axis=0))


def place(item, size: tuple, margin: float, fill) -> tuple:
    """The item centred on a canvas of `size` with `margin` all round, scaled uniformly (never stretched) to fit inside
    the margin; `fill` the canvas colour (an RGBA tuple; alpha 0 for transparent). Returns (canvas, scale used)."""
    from PIL import Image

    width, height = size
    room = (width * (1 - 2 * margin), height * (1 - 2 * margin))
    scale = min(room[0] / item.width, room[1] / item.height)
    fitted = item.resize((max(1, round(item.width * scale)), max(1, round(item.height * scale))), Image.LANCZOS)
    canvas = Image.new("RGBA", size, fill)
    at = ((width - fitted.width) // 2, (height - fitted.height) // 2)
    canvas.alpha_composite(fitted.convert("RGBA"), at)
    return canvas, scale


def watermark(canvas, logo_path: str) -> tuple:
    """His logo, small (at most `WATERMARK_MAX` of the width, at `WATERMARK_OPACITY`), in the bottom-right corner.
    Returns (canvas, log entry or None, what went wrong or None)."""
    from PIL import Image, UnidentifiedImageError

    path = Path(str(logo_path or ""))
    if not logo_path:
        return canvas, None, None
    if not path.is_file():
        return canvas, None, f"The logo file {path.name} isn't there: no watermark."
    try:
        logo = Image.open(path).convert("RGBA")
    except (UnidentifiedImageError, OSError):
        return canvas, None, f"The logo file {path.name} isn't a picture I can open: no watermark."
    width = max(1, round(canvas.width * WATERMARK_MAX))
    logo = logo.resize((width, max(1, round(logo.height * width / logo.width))), Image.LANCZOS)
    alpha = logo.getchannel("A").point(lambda v: int(v * WATERMARK_OPACITY))
    logo.putalpha(alpha)
    pad = round(canvas.width * 0.03)
    out = canvas.copy()
    out.alpha_composite(logo, (canvas.width - logo.width - pad, canvas.height - logo.height - pad))
    return out, {"step": "watermark", "what": "his logo added in a corner",
                 "amount": {"width_fraction": WATERMARK_MAX, "opacity": WATERMARK_OPACITY},
                 "limit": f"at most {WATERMARK_MAX:.0%} of the width"}, None


# ------------------------------------------------------------------ the honesty check and the summary


def check(edits: list) -> list[str]:
    """Pure logic. What in an edit log breaks the honesty rule ([] when nothing does): an unknown step, or an amount
    past its limit. Run on every output (and by the tests)."""
    allowed = {"upright", "scale", "background", "white_balance", "levels", "sharpen", "frame", "watermark",
               "saturation"}
    wrong = []
    for entry in edits:
        step, amount = entry.get("step"), entry.get("amount") or {}
        if step not in allowed:
            wrong.append(f"{step}: not an allowed adjustment")
        elif step == "white_balance" and any(abs(float(g) - 1) > WB_MAX + 1e-6 for g in amount.values()):
            wrong.append("white balance past its limit")
        elif step == "levels" and (not 1 / LEVELS_MAX_GAIN - 1e-6 <= float(amount.get("gain", 1)) <= LEVELS_MAX_GAIN
                                   + 1e-6 or float(amount.get("black_point", 0)) > LEVELS_MAX_SHIFT):
            wrong.append("levels past their limit")
        elif step == "sharpen" and float(amount.get("percent", 0)) > SHARPEN_MAX_PERCENT:
            wrong.append("sharpening past its limit")
        elif step == "saturation" and float(amount.get("factor", 1)) != SATURATION:
            wrong.append("saturation changed")
    return wrong


def summary(edits: list) -> str:
    """Pure logic. The edit log in a few words a listing can carry ("background removed, light balanced, ...")."""
    words = {"background": None, "white_balance": "light balanced", "levels": "exposure evened",
             "sharpen": "mildly sharpened", "frame": "centred", "watermark": "logo added", "upright": "turned upright"}
    out = []
    for entry in edits:
        step = entry.get("step")
        if step == "background":
            out.append("background removed" if entry.get("amount", {}).get("removed") else "real background kept")
        elif words.get(step) and words[step] not in out:
            out.append(words[step])
    return ", ".join(out) + ("; no colour boost, no retouching" if out else "no changes")


# ------------------------------------------------------------------ the whole job


def _save_image(image, path: Path, **kw) -> None:
    """An image written beside its final name, then moved into place (never half a file under the real name)."""
    partial = path.with_name(f".{path.name}.part")
    image.save(partial, format="PNG" if path.suffix.lower() == ".png" else "JPEG", **kw)
    partial.replace(path)


def _flat(canvas, colour=(255, 255, 255)):
    """An RGBA canvas flattened onto a solid colour, as RGB (for a JPEG)."""
    from PIL import Image

    base = Image.new("RGBA", canvas.size, colour + (255,))
    base.alpha_composite(canvas)
    return base.convert("RGB")


def preview(before, after, path: Path) -> None:
    """A side-by-side before/after image for his approval: the photo he sent on the left, the square on the right, at
    `PREVIEW_HEIGHT`, each labelled."""
    from PIL import Image, ImageDraw

    def fit(im):
        """One side, scaled to the preview's height."""
        h = PREVIEW_HEIGHT
        return im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)

    left, right = fit(before.convert("RGB")), fit(_flat(after) if after.mode == "RGBA" else after.convert("RGB"))
    gap, band = 24, 48
    sheet = Image.new("RGB", (left.width + right.width + gap * 3, PREVIEW_HEIGHT + band + gap), (40, 40, 40))
    sheet.paste(left, (gap, band))
    sheet.paste(right, (left.width + gap * 2, band))
    draw = ImageDraw.Draw(sheet)
    draw.text((gap, 14), "Before (as sent)", fill=(235, 235, 235))
    draw.text((left.width + gap * 2, 14), "After (for approval)", fill=(235, 235, 235))
    _save_image(sheet, path, quality=88)


def folder_for(source: Path, data_dir) -> Path:
    """A new output folder under `data_dir`'s `studio_media`, named for the photo and the minute (a second run that
    minute gets "-2")."""
    base = Path(data_dir) / FOLDER
    stem = f"{_slug(Path(source).stem)}-{datetime.now().strftime('%Y%m%d-%H%M')}"
    here, n = base / stem, 2
    while here.exists():
        here, n = base / f"{stem}-{n}", n + 1
    here.mkdir(parents=True)
    return here


def process(path, data_dir, options: Optional[dict] = None) -> dict:
    """A photo he sent made into stock photos (see the module's opening). Options: background ("white", "transparent"
    or "keep"), white_balance ("gray_world", "white_patch" or "off"), levels and sharpen (True/False), margin (a
    fraction, clamped), watermark (his logo's file path, or ""). Returns {folder, files: {original, square, portrait,
    cutout (or ""), preview, edits}, edits, summary, said, missing}. ValueError for a file that isn't a photo, or one
    whose result would break the honesty rule (never written)."""
    source = Path(str(path or ""))
    if not source.is_file():
        raise ValueError("I can't find that photo.")
    if source.suffix.lower() not in PHOTO_TYPES:
        raise ValueError("That isn't a photo (jpg, png, webp...).")
    opts = options_with_defaults(options)
    original, turned = _open(source)
    edits: list[dict] = [{"step": "saturation", "what": "colour saturation left as it was",
                          "amount": {"factor": SATURATION}, "limit": "never changed"}]
    if turned:
        edits.append({"step": "upright", "what": "turned upright by the camera's orientation tag",
                      "amount": {}, "limit": "a quarter turn or mirror only"})
    rgb, scale = _shrink(original)
    if scale != 1.0:
        edits.append({"step": "scale", "what": "scaled down uniformly to work on", "amount": {"scale": round(scale, 3)},
                      "limit": "uniform"})
    missing: list[str] = []
    cut, mask = None, None
    if opts["background"] in ("white", "transparent"):
        cut, problem = remove_background(rgb)
        if problem:
            missing.append(problem)
        else:
            mask = cut.getchannel("A")
    edits.append({"step": "background", "what": (f"background removed ({opts['background']})" if cut is not None
                                                 else "real background kept"),
                  "amount": {"removed": cut is not None}, "limit": "the item's own pixels unchanged"})
    if opts["white_balance"] not in ("off", False):
        rgb, entry = white_balance(rgb, mask, opts["white_balance"])
        if entry:
            edits.append(entry)
    if opts["levels"]:
        rgb, entry = levels(rgb, mask)
        if entry:
            edits.append(entry)
    if opts["sharpen"]:
        rgb, entry = sharpen(rgb)
        edits.append(entry)
    if cut is not None:
        item = rgb.convert("RGBA")
        item.putalpha(mask)
        box = mask.point(lambda v: 255 if v > 16 else 0).getbbox() or (0, 0, item.width, item.height)
        item = item.crop(box)
        fill = (255, 255, 255, 255) if opts["background"] == "white" else (255, 255, 255, 0)
    else:
        item = rgb.convert("RGBA")
        fill = _border_colour(rgb) + (255,)
    edits.append({"step": "frame", "what": "centred with an even margin" + ("" if cut is not None else
                                                                             ", padded with the photo's own edge colour"),
                  "amount": {"margin": round(opts["margin"], 3)}, "limit": f"margin {MARGIN_RANGE[0]}-{MARGIN_RANGE[1]}"})
    square, _ = place(item, SQUARE, opts["margin"], fill)
    portrait, _ = place(item, PORTRAIT, opts["margin"], fill)
    if opts["watermark"]:
        square, entry, problem = watermark(square, opts["watermark"])
        portrait, _, _ = watermark(portrait, opts["watermark"])
        if entry:
            edits.append(entry)
        if problem:
            missing.append(problem)
    wrong = check(edits)
    if wrong:  # never written: a result past the limits isn't his item
        raise ValueError("That would change the item past what's honest: " + "; ".join(wrong))
    here = folder_for(source, data_dir)
    files = {"original": str(here / f"original{source.suffix.lower()}")}
    shutil.copy2(source, files["original"])
    transparent = cut is not None and opts["background"] == "transparent"
    files["square"] = str(here / ("square.png" if transparent else "square.jpg"))
    files["portrait"] = str(here / ("portrait_4x5.png" if transparent else "portrait_4x5.jpg"))
    if transparent:
        _save_image(square, Path(files["square"]))
        _save_image(portrait, Path(files["portrait"]))
    else:
        _save_image(_flat(square, fill[:3]), Path(files["square"]), quality=92)
        _save_image(_flat(portrait, fill[:3]), Path(files["portrait"]), quality=92)
    files["cutout"] = ""
    if cut is not None:
        files["cutout"] = str(here / "cutout.png")
        cutout = rgb.convert("RGBA")
        cutout.putalpha(mask)
        _save_image(cutout.crop(box), Path(files["cutout"]))
    files["preview"] = str(here / "preview.jpg")
    preview(original, square, Path(files["preview"]))
    said_summary = summary(edits)
    files["edits"] = str(here / "edits.json")
    atomic_write_text(Path(files["edits"]), json.dumps(
        {"source": source.name, "made": datetime.now().isoformat(timespec="seconds"), "options": {
            k: (Path(v).name if k == "watermark" and v else v) for k, v in opts.items()},
         "summary": said_summary, "edits": edits, "missing": missing}, indent=1))
    said = f"Made the stock photos ({said_summary}). Look at the before and after, then use them."
    if missing:
        said += " " + " ".join(missing)
    return {"folder": str(here), "files": files, "edits": edits, "summary": said_summary, "said": said,
            "missing": missing}
