"""Tests for her desktop sound theme (core/kde_sounds.py, D8): the tunes are web/sound.js's, the files are real
WAVs, and the same notes always make the same bytes."""

import io
import re
import wave
from pathlib import Path

from core import kde_sounds

SOUND_JS = (Path(__file__).resolve().parent.parent / "web" / "sound.js").read_text(encoding="utf-8")


def test_every_tune_frequency_is_one_web_sound_js_plays():
    """Each note's frequency appears in that tune's line in web/sound.js, so the desktop and the pages sound alike."""
    for name, notes in kde_sounds.TUNES.items():
        line = re.search(rf"^\s*{name}: .*$", SOUND_JS, re.M)
        assert line, name
        for freq, *_ in notes:
            assert f"{freq:g}" in line.group(0), (name, freq)


def test_the_theme_files_are_wavs_and_deterministic():
    """Every sound is a mono WAV under a second long; two runs give the same bytes; the index inherits ocean."""
    made = kde_sounds.files()
    assert made == kde_sounds.files()
    assert b"Inherits=ocean" in made["index.theme"]
    for name in kde_sounds.SOUNDS:
        with wave.open(io.BytesIO(made[f"stereo/{name}.wav"])) as w:
            assert w.getnchannels() == 1 and w.getframerate() == kde_sounds.RATE
            assert 0 < w.getnframes() / w.getframerate() < 1.0


def test_write_puts_the_theme_in_a_folder(tmp_path):
    """The image's build writes the whole theme into the folder it names."""
    assert kde_sounds.write(tmp_path / "mia") == len(kde_sounds.SOUNDS) + 1
    assert (tmp_path / "mia" / "stereo" / "message-new-instant.wav").is_file()
