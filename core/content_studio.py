"""
core.content_studio
=====================

His raw clips and photos made into postable content (docs/future/MAKER_BUSINESS_OS_PLAN.md), for the approval queue
(core/publish_queue.py): the media each platform takes, and the words for each, from his own records only.

**Video** (`make_video`, ffmpeg as a subprocess; `ffmpeg_path()` finds it on PATH): the leading and trailing silence
and any dead gap longer than `DEAD_GAP` seconds cut out (ffmpeg's silencedetect, `silences`, then `keep_spans`, pure
logic), then two versions: a vertical 9:16 centre crop at 1080x1920 (Reels, TikTok) and a wide 16:9 at 1920x1080
(Etsy, Reddit), each H.264/AAC with fast start; captions burned in from his speech when faster_whisper is installed
(else none, and said); his logo in a corner when he's chosen one; a cover frame as a JPEG; each version held to the
platform's length cap (`MAX_SECONDS`). Nothing in a clip is changed but its timing and framing: no filters, no
speed-ups, no added footage.

**Length caps** (`MAX_SECONDS`) are what each platform took when this was written, to be checked against the platform's
own help before relying on them: Instagram Reels by the API 3 s to 15 min, though Reels over 90 s are shown less;
Facebook Page Reels 3-90 s; TikTok uploads up to 10 min; an Etsy listing video 5-15 s.

**Photos** go through core/photo_studio.py (`process`), with its honesty rule.

**Words** (`post_texts`) come ONLY from the record he passes in (core/post_queue.py's rule: nothing is claimed his
records don't say): the product's name, wood or material, size, finish, story, price and link, each used only when it's
there. One version a platform (Facebook, Instagram, TikTok, Etsy, Marketplace, Pinterest, Reddit), each the length and
shape that platform takes, with hashtags from the product's category and wood (`hashtags`), never a trending tag that
isn't about it. Reddit's is a title line (Reddit takes up to `REDDIT_TITLE` characters) and then a plain body: the
story and facts, no hashtags, no selling line, the link only at the end.

`prepare(paths, data_dir, record, platforms, options)` does it all for a draft: {media: {platform: [files]}, texts,
log, said}.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Optional

from core.atomic_write import atomic_write_text
from core.logger import get_logger

log = get_logger(__name__)

PLATFORMS = ("facebook", "instagram", "tiktok", "etsy", "marketplace", "pinterest", "reddit")
ON_ASK = ("reddit",)  # only when he names it: a community post is his choice each time, not every draft's
VERTICAL_PLATFORMS = ("facebook", "instagram", "tiktok", "pinterest")
# Seconds each platform takes, to be checked against its own help (see the module's opening).
MAX_SECONDS = {"instagram": 90, "facebook": 90, "tiktok": 600, "etsy": 15, "pinterest": 300}
MIN_SECONDS = {"instagram": 3, "facebook": 3, "etsy": 5}
WIDE_MAX = 600
SILENCE_DB = -35  # quieter than this is silence
SILENCE_MIN = 0.6  # seconds of quiet before ffmpeg calls it silence
DEAD_GAP = 1.2  # an inner silence longer than this is cut
PAD = 0.15  # seconds of quiet kept on each side of a cut, so speech isn't clipped
VERTICAL = (1080, 1920)
WIDE = (1920, 1080)
LOGO_FRACTION = 0.12
VIDEO_TYPES = (".mp4", ".mov", ".m4v", ".avi", ".mkv", ".webm")
TEXT_MAX = {"facebook": 2000, "instagram": 2200, "tiktok": 2200, "etsy": 4000, "marketplace": 1000, "pinterest": 500,
            "reddit": 40000}
TAG_COUNT = {"facebook": 3, "instagram": 10, "tiktok": 5, "marketplace": 0, "pinterest": 5, "reddit": 0}
REDDIT_TITLE = 300  # Reddit's limit for a post's title
ETSY_TAGS, ETSY_TAG_LEN, ETSY_TITLE = 13, 20, 140
WHISPER_MISSING = "Captions need faster-whisper (pip install faster-whisper): the videos were made without them."
FFMPEG_MISSING = "Making videos needs ffmpeg on this PC (winget install ffmpeg): photos still work."

# Hashtags for a product's category: a keyword in its category or name -> tags about that kind of thing.
CATEGORY_TAGS = {
    "cutting board": ["cuttingboard", "butcherblock", "kitchendecor"],
    "board": ["cuttingboard", "kitchendecor"],
    "bowl": ["woodbowl", "woodturning"],
    "spoon": ["woodenspoon", "spooncarving"],
    "table": ["furniture", "tabledesign"],
    "bench": ["furniture", "bench"],
    "shelf": ["shelf", "homedecor"],
    "sign": ["woodsign", "homedecor"],
    "box": ["woodenbox", "keepsake"],
    "planter": ["planter", "plants"],
    "coaster": ["coasters", "homedecor"],
    "toy": ["woodentoys"],
    "jewelry": ["handmadejewelry"],
    "candle": ["candles", "homedecor"],
    "print": ["3dprinting"],
    "decor": ["homedecor"],
}


def ffmpeg_path() -> Optional[str]:
    """ffmpeg on this PC's PATH, or None."""
    return shutil.which("ffmpeg")


def _run(args: list, cwd: Optional[Path] = None, timeout: int = 900) -> subprocess.CompletedProcess:
    """One ffmpeg or ffprobe run, its output captured; ValueError with ffmpeg's last words when it fails."""
    try:
        done = subprocess.run(args, cwd=str(cwd) if cwd else None, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired) as problem:
        raise ValueError(f"ffmpeg didn't finish ({problem.__class__.__name__}).") from None
    if done.returncode != 0:
        tail = (done.stderr or "").strip().splitlines()[-1:] or ["no reason given"]
        raise ValueError(f"ffmpeg couldn't make it: {tail[0][:200]}")
    return done


def probe(path: Path) -> dict:
    """{duration, width, height, audio} of a clip, from ffprobe (or ffmpeg's own header when there's no ffprobe)."""
    ffprobe = shutil.which("ffprobe")
    if ffprobe:
        done = _run([ffprobe, "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
                     "-of", "json", str(path)])
        got = json.loads(done.stdout or "{}")
        streams = got.get("streams") or []
        video = next((s for s in streams if s.get("codec_type") == "video"), {})
        return {"duration": float((got.get("format") or {}).get("duration") or 0),
                "width": int(video.get("width") or 0), "height": int(video.get("height") or 0),
                "audio": any(s.get("codec_type") == "audio" for s in streams)}
    done = subprocess.run([ffmpeg_path() or "ffmpeg", "-hide_banner", "-i", str(path)], capture_output=True,
                          text=True, encoding="utf-8", errors="replace",
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    head = done.stderr or ""
    d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", head)
    size = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", head)
    return {"duration": (int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3])) if d else 0.0,
            "width": int(size[1]) if size else 0, "height": int(size[2]) if size else 0, "audio": "Audio:" in head}


def parse_silences(text: str) -> list[tuple]:
    """Pure logic. ffmpeg silencedetect's log as [(start, end)] (an unclosed silence ends at None: the clip's end)."""
    out, start = [], None
    for line in str(text or "").splitlines():
        m = re.search(r"silence_start: (-?[\d.]+)", line)
        if m:
            start = max(0.0, float(m[1]))
            continue
        m = re.search(r"silence_end: ([\d.]+)", line)
        if m and start is not None:
            out.append((start, float(m[1])))
            start = None
    if start is not None:
        out.append((start, None))
    return out


def silences(path: Path) -> list[tuple]:
    """The quiet stretches in a clip's sound, from ffmpeg's silencedetect (`SILENCE_DB`, `SILENCE_MIN`)."""
    done = _run([ffmpeg_path() or "ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
                 f"silencedetect=noise={SILENCE_DB}dB:d={SILENCE_MIN}", "-f", "null", "-"])
    return parse_silences(done.stderr)


def keep_spans(duration: float, quiet: list, gap: float = DEAD_GAP, pad: float = PAD) -> list[tuple]:
    """Pure logic. The stretches of a clip to keep: everything but the leading and trailing silence and any inner
    silence longer than `gap`, with `pad` seconds of quiet left on each side of a cut. The whole clip when it's all
    silence (nothing to tell speech from)."""
    cuts = []
    for start, end in quiet:
        end = duration if end is None else min(end, duration)
        if end <= start:
            continue
        leading, trailing = start <= 0.05, end >= duration - 0.05
        if leading and trailing:
            return [(0.0, round(duration, 3))]
        if leading:
            cuts.append((0.0, max(0.0, end - pad)))
        elif trailing:
            cuts.append((min(duration, start + pad), duration))
        elif end - start > gap:
            cuts.append((start + pad, end - pad))
    spans, at = [], 0.0
    for start, end in sorted(cuts):
        if start > at + 0.05:
            spans.append((round(at, 3), round(start, 3)))
        at = max(at, end)
    if at < duration - 0.05:
        spans.append((round(at, 3), round(duration, 3)))
    return spans or [(0.0, round(duration, 3))]


def _encode() -> list:
    """The encoding every version shares: H.264, yuv420p, AAC, fast start (what Reels and TikTok take)."""
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac",
            "-b:a", "128k", "-ar", "44100", "-movflags", "+faststart"]


def cut(source: Path, spans: list, out: Path, audio: bool) -> None:
    """The kept spans joined into one clip (trim and concat, re-encoded so every cut is exact)."""
    parts, labels = [], ""
    for i, (start, end) in enumerate(spans):
        parts.append(f"[0:v]trim=start={start}:end={end},setpts=PTS-STARTPTS[v{i}]")
        labels += f"[v{i}]"
        if audio:
            parts.append(f"[0:a]atrim=start={start}:end={end},asetpts=PTS-STARTPTS[a{i}]")
            labels += f"[a{i}]"
    parts.append(f"{labels}concat=n={len(spans)}:v=1:a={1 if audio else 0}" + ("[v][a]" if audio else "[v]"))
    args = [ffmpeg_path() or "ffmpeg", "-y", "-hide_banner", "-i", str(source), "-filter_complex", ";".join(parts),
            "-map", "[v]"] + (["-map", "[a]"] if audio else []) + _encode() + [str(out)]
    _run(args)


def srt_time(seconds: float) -> str:
    """Pure logic. Seconds as an SRT timestamp ("00:01:02,500")."""
    ms = max(0, round(seconds * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def captions(clip: Path, out: Path) -> tuple:
    """An SRT of his speech in the clip, through faster_whisper when it's installed (a small model, on the CPU).
    Returns (the SRT's path or None, what's missing or None)."""
    try:
        from faster_whisper import WhisperModel  # optional: pip install faster-whisper
    except ImportError:
        return None, WHISPER_MISSING
    try:
        model = WhisperModel("small", device="cpu", compute_type="int8")
        segments, _ = model.transcribe(str(clip), vad_filter=True)
        lines = []
        for i, seg in enumerate(segments, 1):
            words = str(seg.text or "").strip()
            if words:
                lines.append(f"{i}\n{srt_time(seg.start)} --> {srt_time(seg.end)}\n{words}\n")
    except Exception:  # noqa: BLE001 - captions that fail leave the video without them
        log.exception("Captions failed")
        return None, "Captions couldn't be made from this clip: the videos were made without them."
    if not lines:
        return None, "No speech heard for captions."
    atomic_write_text(out, "\n".join(lines))
    return out, None


def frame_filter(size: tuple, subtitles: Optional[str]) -> str:
    """Pure logic. The video filter for one version: the largest centre crop of the target's shape, scaled to it,
    then the captions burned in when there are some (`subtitles`: the SRT's name, in the working folder)."""
    w, h = size
    chain = (f"crop='min(iw,ih*{w}/{h})':'min(ih,iw*{h}/{w})',scale={w}:{h},setsar=1")
    if subtitles:
        chain += f",subtitles={subtitles}:force_style='Fontsize={14 if h > w else 20},Outline=2,MarginV=40'"
    return chain


def version(clip: Path, out: Path, size: tuple, seconds: Optional[float], subtitles: Optional[str],
            logo: Optional[Path], audio: bool) -> None:
    """One version of the clip: framed (`frame_filter`), his logo in the bottom-right corner when given, held to
    `seconds`. Runs in the output folder, so the captions' file is named without a drive (ffmpeg's subtitles filter
    reads a Windows path badly)."""
    args = [ffmpeg_path() or "ffmpeg", "-y", "-hide_banner", "-i", clip.name]
    chain = frame_filter(size, subtitles)
    if logo is not None:
        args += ["-i", str(logo)]
        width = round(size[0] * LOGO_FRACTION)
        graph = (f"[0:v]{chain}[base];[1:v]scale={width}:-1,format=rgba,colorchannelmixer=aa=0.6[logo];"
                 f"[base][logo]overlay=W-w-{round(size[0] * 0.03)}:H-h-{round(size[0] * 0.03)}[v]")
        args += ["-filter_complex", graph, "-map", "[v]"] + (["-map", "0:a"] if audio else [])
    else:
        args += ["-vf", chain] + ([] if audio else ["-an"])
    if seconds:
        args += ["-t", f"{seconds:.2f}"]
    args += _encode() + [out.name]
    _run(args, cwd=clip.parent)


def cover(clip: Path, out: Path, at: float) -> None:
    """A cover frame from the clip at `at` seconds, as a JPEG."""
    _run([ffmpeg_path() or "ffmpeg", "-y", "-hide_banner", "-ss", f"{max(0.0, at):.2f}", "-i", str(clip),
          "-frames:v", "1", "-q:v", "2", str(out)])


def caps_for(platforms) -> dict:
    """Pure logic. {vertical, wide}: the seconds each version is held to for these platforms (the shortest cap among
    the vertical ones; Etsy's for the wide one when Etsy is among them, else `WIDE_MAX`)."""
    vertical = [MAX_SECONDS[p] for p in platforms if p in VERTICAL_PLATFORMS and p in MAX_SECONDS]
    return {"vertical": min(vertical) if vertical else MAX_SECONDS["tiktok"],
            "wide": MAX_SECONDS["etsy"] if "etsy" in platforms else WIDE_MAX}


def make_video(path, data_dir, options: Optional[dict] = None) -> dict:
    """A clip made into posting versions (see the module's opening). Options: platforms (which caps to hold to), logo
    (his logo's file), captions (True to try; on by default), trim (True: cut silence; on by default). Returns
    {folder, files: {original, trimmed, vertical, wide, cover, captions (or "")}, log, said, missing}. ValueError
    without ffmpeg or for a file that isn't a video."""
    from core.photo_studio import folder_for

    source = Path(str(path or ""))
    if not source.is_file():
        raise ValueError("I can't find that clip.")
    if source.suffix.lower() not in VIDEO_TYPES:
        raise ValueError("That isn't a video (mp4, mov...).")
    if ffmpeg_path() is None:
        raise ValueError(FFMPEG_MISSING)
    opts = {"platforms": list(PLATFORMS), "logo": "", "captions": True, "trim": True, **(options or {})}
    info = probe(source)
    if info["duration"] <= 0:
        raise ValueError("That clip has no length I can read.")
    here = folder_for(source, data_dir)
    files: dict = {"original": str(here / f"original{source.suffix.lower()}")}
    shutil.copy2(source, files["original"])
    notes: list[dict] = []
    missing: list[str] = []
    spans = [(0.0, info["duration"])]
    if opts["trim"] and info["audio"]:
        spans = keep_spans(info["duration"], silences(source))
    trimmed = here / "trimmed.mp4"
    cut(source, spans, trimmed, info["audio"])
    kept = sum(e - s for s, e in spans)
    notes.append({"step": "trim", "what": "silence and dead gaps cut" if len(spans) > 1 or kept < info["duration"] - 0.1
                  else "nothing cut", "amount": {"from": round(info["duration"], 2), "to": round(kept, 2),
                                                 "spans": spans}})
    files["trimmed"] = str(trimmed)
    srt = None
    if opts["captions"] and info["audio"]:
        srt, problem = captions(trimmed, here / "captions.srt")
        if problem:
            missing.append(problem)
    files["captions"] = str(srt) if srt else ""
    logo = Path(opts["logo"]) if opts.get("logo") and Path(opts["logo"]).is_file() else None
    if opts.get("logo") and logo is None:
        missing.append("The logo file isn't there: no logo on the videos.")
    caps = caps_for(opts["platforms"])
    for name, size in (("vertical", VERTICAL), ("wide", WIDE)):
        out = here / f"{name}.mp4"
        held = caps[name] if kept > caps[name] else None
        version(trimmed, out, size, held, srt.name if srt else None, logo, info["audio"])
        files[name] = str(out)
        notes.append({"step": name, "what": f"{size[0]}x{size[1]} centre crop" + (", captions" if srt else "") +
                      (", logo" if logo else ""), "amount": {"seconds": round(min(kept, held or kept), 2),
                                                             "held_to": held}})
        if held:
            missing.append(f"The {name} version is held to {held:g} seconds (the longest its platforms take); the "
                           "rest is in the trimmed clip.")
    files["cover"] = str(here / "cover.jpg")
    cover(trimmed, Path(files["cover"]), min(1.0, kept / 3))
    short = [p for p, s in MIN_SECONDS.items() if p in opts["platforms"] and kept < s]
    if short:
        missing.append(f"At {kept:.1f} seconds it's shorter than {', '.join(short)} take{'s' if len(short) == 1 else ''}.")
    atomic_write_text(here / "edits.json", json.dumps({"source": source.name, "log": notes, "missing": missing},
                                                      indent=1))
    said = f"Made the videos: {kept:.0f} seconds after trimming, vertical and wide, with a cover frame."
    if missing:
        said += " " + " ".join(missing)
    return {"folder": str(here), "files": files, "log": notes, "said": said, "missing": missing}


# ------------------------------------------------------------------ the words, from his records only


def _field(record: dict, *names) -> str:
    """Pure logic. The first of these fields the record has, as trimmed text ("" when none)."""
    for name in names:
        value = str((record or {}).get(name) or "").strip()
        if value:
            return value
    return ""


def _tag(words: str) -> str:
    """Pure logic. Words as one hashtag's text ("Black Walnut" is "blackwalnut")."""
    return re.sub(r"[^a-z0-9]", "", str(words or "").lower())


def hashtags(record: dict, count: int) -> list[str]:
    """Pure logic. Up to `count` hashtags (without "#") about this product, from its category and name
    (`CATEGORY_TAGS`) and its wood, then "handmade" (his products are made by hand, as core/post_queue.py's posts
    say); [] for a count of 0."""
    if count <= 0:
        return []
    about = f"{_field(record, 'category')} {_field(record, 'name')}".lower()
    tags: list[str] = []
    for key, found in CATEGORY_TAGS.items():
        if key in about:
            tags += found
    wood = _field(record, "wood", "material")
    if wood:
        tags.append(_tag(wood))
        tags.append("woodworking" if _field(record, "wood") else "")
    category = _tag(_field(record, "category"))
    if category and len(category) <= 24:
        tags.append(category)
    tags.append("handmade")
    out: list[str] = []
    for t in tags:
        if t and t not in out:
            out.append(t)
    return out[:count]


def _price(record: dict) -> str:
    """Pure logic-ish. The record's price in his currency (core/region.money), or "" without one."""
    raw = (record or {}).get("price")
    try:
        value = float(raw)
    except (TypeError, ValueError):
        return ""
    if value <= 0:
        return ""
    try:
        from core.region import money

        return money(value)
    except Exception:  # noqa: BLE001 - a number is still the number
        return f"{value:.2f}"


def _facts(record: dict) -> list[str]:
    """Pure logic. The record's facts as short sentences: wood or material, size, finish. Only what's there."""
    out = []
    wood, size, finish = _field(record, "wood"), _field(record, "size", "dimensions"), _field(record, "finish")
    material = _field(record, "material")
    if wood:
        out.append(f"Made from {wood}.")
    elif material:
        out.append(f"Made from {material}.")
    if size:
        out.append(f"Size: {size}.")
    if finish:
        out.append(f"Finish: {finish}.")
    return out


def _cap(text: str, most: int) -> str:
    """Pure logic. Text held to `most` characters, cut at a word."""
    return text if len(text) <= most else text[:most - 1].rsplit(" ", 1)[0] + "…"


def post_text(record: dict, platform: str) -> str:
    """Pure logic. One platform's words for a post from his record only (see the module's opening): ValueError without
    the product's name (a post has to be about something he named). Reddit's starts with its title line (the name,
    held to `REDDIT_TITLE`), then the body."""
    name = _field(record, "name")
    if not name:
        raise ValueError("A post needs the product's name from your records.")
    story = _field(record, "story", "description")
    story = story.split("\n")[0] if platform in ("tiktok",) else story
    facts, price, link = _facts(record), _price(record), _field(record, "link", "url")
    tags = " ".join(f"#{t}" for t in hashtags(record, TAG_COUNT.get(platform, 0)))
    if platform == "etsy":
        title = _cap(" | ".join(x for x in (name, _field(record, "wood", "material"), _field(record, "size")) if x),
                     ETSY_TITLE)
        etsy_tags = [t for t in (_tag_words(x) for x in hashtags(record, 30)) if t][:ETSY_TAGS]
        body = "\n\n".join(x for x in (story, " ".join(facts), "Made by hand in my shop.") if x)
        return _cap(f"{title}\n\n{body}\n\nTags: {', '.join(etsy_tags)}", TEXT_MAX["etsy"])
    if platform == "reddit":  # a title line, then a plain body: no hashtags, no selling line, the link last
        body = [story, " ".join(facts), "Made by hand in my shop.", link]
        text = _cap(name, REDDIT_TITLE) + "\n\n" + "\n\n".join(x for x in body if x)
        return _cap(text, TEXT_MAX["reddit"])
    if platform == "marketplace":
        lines = [name + (f" - {price}" if price else ""), story, " ".join(facts), "Made by hand in my shop."]
    elif platform == "tiktok":
        lines = [name + (f": {story}" if story else ""), tags]
    elif platform == "pinterest":  # a Pin's description: what it is, then the link carries the rest
        lines = [name + (f": {story}" if story else ""), " ".join(facts), link, tags]
    elif platform == "instagram":
        lines = [name, story, " ".join(facts), (f"{price}. " if price else "") + "Message me if you'd like one.", tags]
    else:  # facebook
        lines = [name, story, " ".join(facts), (f"{price}. " if price else "") + "Message me if you'd like one.",
                 link, tags]
    return _cap("\n\n".join(x for x in lines if x), TEXT_MAX.get(platform, 2000))


def _tag_words(tag: str) -> str:
    """Pure logic. A hashtag as an Etsy tag (Etsy takes up to 20 characters a tag)."""
    return tag[:ETSY_TAG_LEN]


def post_texts(record: dict, platforms=PLATFORMS) -> dict:
    """Pure logic. {platform: words} for each platform asked, from his record only."""
    return {p: post_text(record, p) for p in platforms if p in PLATFORMS}


# ------------------------------------------------------------------ a draft's media and words together


def media_for(results: list, platforms) -> dict:
    """Pure logic. Which made files go to which platform: photos as the square (Facebook, Etsy, Marketplace, Reddit) or
    the 4:5 (Instagram, Pinterest); a video as the vertical (Facebook and Instagram Reels, TikTok) or the wide (Etsy,
    Reddit); Marketplace takes photos only, and a platform with nothing it takes gets []."""
    out: dict = {p: [] for p in platforms}
    for made in results:
        files = made.get("files") or {}
        is_video = bool(files.get("vertical"))
        for p in platforms:
            if is_video:
                wide = p in ("etsy", "reddit")
                pick = files.get("wide") if wide else (None if p == "marketplace" else files.get("vertical"))
            else:
                pick = files.get("portrait") if p in ("instagram", "pinterest") else files.get("square")
            if pick:
                out[p].append(pick)
    for p in out:
        videos = [f for f in out[p] if f.endswith(".mp4")]
        if videos and p in VERTICAL_PLATFORMS:
            out[p] = videos[:1]  # a Reel is one video
        elif p == "instagram":
            out[p] = out[p][:10]  # a carousel takes up to ten
        elif p == "pinterest":
            out[p] = out[p][:1]  # a Pin is one picture
    return out


def prepare(paths: list, data_dir, record: dict, platforms=PLATFORMS, options: Optional[dict] = None) -> dict:
    """Photos and clips he sent, and his product's record, made into a draft's parts: {media: {platform: [files]},
    texts: {platform: words}, made: [each file's result], said, missing}. ValueError with nothing usable."""
    platforms = [p for p in (platforms or PLATFORMS) if p in PLATFORMS]
    texts = post_texts(record, platforms)
    made, missing = [], []
    opts = dict(options or {})
    for path in paths or []:
        suffix = Path(str(path)).suffix.lower()
        try:
            if suffix in VIDEO_TYPES:
                made.append(make_video(path, data_dir, {**opts, "platforms": platforms}))
            else:
                from core import photo_studio

                photo = {k: v for k, v in opts.items() if k in photo_studio.DEFAULTS}
                if opts.get("logo") and not photo.get("watermark"):
                    photo["watermark"] = opts["logo"]
                made.append(photo_studio.process(path, data_dir, photo))
        except ValueError as problem:
            missing.append(f"{Path(str(path)).name}: {problem}")
    if not made:
        raise ValueError("Nothing could be made: " + (" ".join(missing) or "no photos or clips were given."))
    for m in made:
        missing += [x for x in m.get("missing") or [] if x not in missing]
    media = media_for(made, platforms)
    said = f"Made {len(made)} piece{'s' if len(made) != 1 else ''} of content for {', '.join(platforms)}."
    return {"media": media, "texts": texts, "made": made, "said": said, "missing": missing}
