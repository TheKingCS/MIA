"""
core.kde_sounds
=================

Her interface sounds as MIA OS's desktop sound theme (DEC-0304, docs/mia_os/MIA_OS_DESKTOP_BUILD_PLAN.md D8; her
sounds are WP-06's, web/sound.js): the same soft tones, so a notification of hers in Plasma's tray sounds like her
on her pages, and so does the desktop's own "message" and "warning" when he keeps her theme.

What: a freedesktop sound theme named "mia" (`index.theme`, inheriting Plasma's own "ocean" for every sound she
hasn't got) with WAV files under `stereo/`: `message-new-instant` (her "message"), `dialog-information` (a card
waiting for him), `dialog-warning` and `dialog-error` (something failing), `complete` (the chime of an objective)
and `bell` (her tick). `TUNES` holds each tune's notes as web/sound.js plays them (frequency, start, length,
volume, wave); tests/test_kde_sounds.py checks every frequency is one sound.js has, so the two can't drift apart.

How: each note is a sine (or triangle) with web/sound.js's envelope (a 20 ms rise and an exponential fade), mixed and
written as 16-bit mono WAV with the standard library, deterministic, so the same notes always give the same bytes.
Nothing binary is committed: the image's build runs `python -m core.kde_sounds /usr/share/sounds/mia`
(os/Containerfile), and xdg/kdeglobals (core/kde_theme.py) names the theme.
"""

from __future__ import annotations

import io
import math
import struct
import sys
import wave
from pathlib import Path

RATE = 44100
THEME = "mia"
GAIN = 3.0  # web/sound.js's volumes are for a page's mix; a desktop sound plays alone, so a little louder

# name -> notes (frequency Hz, start s, length s, volume, wave), as web/sound.js's TUNES play them.
TUNES = {
    "message": [(1046.5, 0.0, 0.25, 0.05, "sine"), (1318.5, 0.1, 0.3, 0.04, "sine")],
    "needsYou": [(659.25, 0.0, 0.5, 0.07, "sine")],
    "error": [(329.63, 0.0, 0.18, 0.08, "triangle"), (261.63, 0.14, 0.3, 0.08, "triangle")],
    "chime": [(880, 0.0, 0.35, 0.18, "sine"), (1318.5, 0.09, 0.5, 0.18, "sine")],
    "tick": [(1200, 0.0, 0.12, 0.08, "sine")],
}

# The freedesktop sound names Plasma plays -> her tune.
SOUNDS = {
    "message-new-instant": "message",
    "dialog-information": "needsYou",
    "dialog-warning": "error",
    "dialog-error": "error",
    "complete": "chime",
    "bell": "tick",
}

INDEX = f"""[Sound Theme]
Name=MIA
Comment=MIA's soft interface sounds (web/sound.js), made by core/kde_sounds.py
Inherits=ocean
Directories=stereo

[stereo]
OutputProfile=stereo
"""


def _wave(kind: str, phase: float) -> float:
    """Pure logic. One sample of a unit wave at `phase` (in cycles): a sine, or a triangle for her "brass"."""
    if kind == "triangle":
        x = phase % 1.0
        return 4 * x - 1 if x < 0.5 else 3 - 4 * x
    return math.sin(2 * math.pi * phase)


def samples(notes: list) -> list[float]:
    """Pure logic. A tune's samples in -1..1: each note with web/sound.js's envelope (from 0.0001 up to its volume in
    20 ms, then an exponential fade back to 0.0001 at its length), all mixed."""
    end = max(start + length for _, start, length, _, _ in notes) + 0.05
    out = [0.0] * int(end * RATE)
    for freq, start, length, volume, kind in notes:
        peak = min(1.0, volume * GAIN)
        first = int(start * RATE)
        for i in range(int((length + 0.05) * RATE)):
            t = i / RATE
            if t < 0.02:
                level = 0.0001 * (peak / 0.0001) ** (t / 0.02)
            elif t < length:
                level = peak * (0.0001 / peak) ** ((t - 0.02) / max(length - 0.02, 1e-6))
            else:
                break
            if first + i < len(out):
                out[first + i] += level * _wave(kind, freq * t)
    return out


def wav_bytes(notes: list) -> bytes:
    """Pure logic. A tune as a 16-bit mono WAV file at RATE."""
    data = b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32000)) for s in samples(notes))
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data)
    return buffer.getvalue()


def files() -> dict[str, bytes]:
    """Pure logic. The theme's files, path (under the theme's folder) -> bytes."""
    made = {"index.theme": INDEX.encode()}
    for name, tune in SOUNDS.items():
        made[f"stereo/{name}.wav"] = wav_bytes(TUNES[tune])
    return made


def write(out: Path) -> int:
    """Writes the theme under `out` (the image's /usr/share/sounds/mia); returns how many files."""
    made = files()
    for rel, data in made.items():
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return len(made)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: python -m core.kde_sounds FOLDER  (the image uses /usr/share/sounds/mia)")
        sys.exit(2)
    print(f"Wrote {write(Path(sys.argv[1]))} files under {sys.argv[1]}.")
