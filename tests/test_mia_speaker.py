"""
tests.test_mia_speaker
========================

MIA's speaker program for the Echo (DEC-0316, devices/speaker/mia_speaker.py), without a device: pairing shows the
code, waits, and keeps the key in a file only its user can read; a declined code stops; a key reported lost is
erased; a spoken turn sends the recording to /api/pocket/v1/voice with the key and plays her voice.
"""

from __future__ import annotations

import base64
import importlib.util
import os
import stat
from pathlib import Path

import pytest

_PATH = Path(__file__).resolve().parent.parent / "devices" / "speaker" / "mia_speaker.py"


@pytest.fixture
def speaker(tmp_path, monkeypatch):
    """The program loaded from its file, its key kept under tmp_path and its sleeps skipped."""
    spec = importlib.util.spec_from_file_location("mia_speaker", _PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "KEY_FILE", str(tmp_path / "key"))
    monkeypatch.setattr(module.time, "sleep", lambda s: None)
    return module


def test_pairing_shows_the_code_and_keeps_the_key_private(speaker, monkeypatch, capsys):
    """It asks, prints the code, polls until approved and writes the key with owner-only permissions."""
    answers = iter([{"request": "r1", "code": "123456", "expires_in": 300},
                    {"state": "waiting"}, {"state": "approved", "key": "k-1"}])
    monkeypatch.setattr(speaker, "_call", lambda *a, **k: next(answers))
    speaker.pair("http://pc:8766", "Echo")
    assert "123456" in capsys.readouterr().out
    assert Path(speaker.KEY_FILE).read_text() == "k-1"
    if os.name != "nt":
        assert stat.S_IMODE(os.stat(speaker.KEY_FILE).st_mode) == 0o600


def test_a_declined_pairing_stops_without_a_key(speaker, monkeypatch):
    """A person declining the code ends pairing and leaves no key."""
    answers = iter([{"request": "r1", "code": "123456"}, {"state": "declined"}])
    monkeypatch.setattr(speaker, "_call", lambda *a, **k: next(answers))
    with pytest.raises(SystemExit):
        speaker.pair("http://pc:8766", "Echo")
    assert not os.path.exists(speaker.KEY_FILE)


def test_one_spoken_turn_sends_the_recording_and_plays_her_voice(speaker, monkeypatch):
    """Triggered once: the recording goes to the voice route with the key, and her WAV is played."""
    Path(speaker.KEY_FILE).write_text("k-1")
    sent, played = [], []
    monkeypatch.setattr(speaker, "wait_for_trigger", lambda button: None)
    monkeypatch.setattr(speaker, "record", lambda seconds, device: b"RIFF-wav")

    def call(server, path, data=None, key="", kind="", timeout=0):
        """Her answer the first time; the second trigger ends the loop."""
        if sent:
            raise KeyboardInterrupt
        sent.append((path, data, key, kind))
        return {"transcript": "hi", "reply": "Hello.", "audio_wav_base64": base64.b64encode(b"voice").decode()}

    monkeypatch.setattr(speaker, "_call", call)
    monkeypatch.setattr(speaker, "play", lambda wav, device: played.append(wav))
    with pytest.raises(KeyboardInterrupt):
        speaker.run("http://pc:8766", "", 6, "", "")
    assert sent == [("/api/pocket/v1/voice", b"RIFF-wav", "k-1", "audio/wav")]
    assert played == [b"voice"]
