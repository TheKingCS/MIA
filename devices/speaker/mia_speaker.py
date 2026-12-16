"""
MIA's speaker program (DEC-0316): what runs on the Echo once Amazon's software is gone, or on any small Linux board
with a microphone and a speaker.

What it does: pairs once with MIA's computer by a code a person approves (like MIA Pocket, the 3DS: the key it gets
reaches only /api/pocket/v1, and a turn from it never approves a card already waiting); then, each time it's
triggered (a button on the device, or Enter over SSH), records what's said, sends it to /api/pocket/v1/voice, and
plays her answer in her own voice.

How: Python's standard library only, plus `arecord` and `aplay` (ALSA's tools, on nearly every Linux). A button is
read straight from its /dev/input event device. The key is kept in a file only this user can read (`--key-file`).
A wake word comes later, once we know what the Echo's chip can run.

    python3 mia_speaker.py pair --server http://192.168.1.20:8766
    python3 mia_speaker.py run  --server http://192.168.1.20:8766 [--button /dev/input/event0] [--seconds 6]
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import uuid

KEY_FILE = os.path.expanduser("~/.mia_speaker_key")
RATE = 16000  # 16 kHz mono 16-bit: what MIA's speech-to-text reads best
EVENT = struct.Struct("llHHi")  # a Linux input_event: seconds, microseconds, type, code, value
EV_KEY = 1


def _call(server: str, path: str, data: bytes | None = None, key: str = "", kind: str = "application/json",
          timeout: float = 120) -> dict:
    """One request to MIA's computer; her JSON answer as a dict. Raises SystemExit with her words on an error."""
    request = urllib.request.Request(server.rstrip("/") + path, data=data, method="POST" if data is not None else "GET")
    request.add_header("Content-Type", kind)
    if key:
        request.add_header("Authorization", "Bearer " + key)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as answer:
            return json.loads(answer.read() or b"{}")
    except urllib.error.HTTPError as problem:
        if problem.code == 410:  # reported lost on the Sign-ins page: forget the key
            if os.path.exists(KEY_FILE):
                os.remove(KEY_FILE)
            raise SystemExit("This speaker was reported lost; its key is erased.") from None
        raise SystemExit(f"MIA said {problem.code}: {problem.read()[:200].decode(errors='replace')}") from None


def pair(server: str, name: str) -> None:
    """Asks to pair, shows the code to approve on the PC or the phone, waits for it and keeps the key."""
    asked = _call(server, "/api/pocket/v1/pair", json.dumps({"device_id": uuid.uuid4().hex, "name": name}).encode())
    print(f"Approve this speaker on the PC or the phone with the code {asked['code']}", flush=True)
    deadline = time.time() + int(asked.get("expires_in", 300))
    while time.time() < deadline:
        time.sleep(3)
        state = _call(server, f"/api/pocket/v1/pair/{asked['request']}")
        if state.get("state") == "approved":
            fd = os.open(KEY_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w") as out:
                out.write(state["key"])
            print("Paired.")
            return
        if state.get("state") in ("declined", "expired"):
            raise SystemExit(f"Pairing {state['state']}.")
    raise SystemExit("The code ran out; pair again.")


def wait_for_trigger(button: str) -> None:
    """Blocks until the button is pressed (its event device), or Enter is pressed when there's no button."""
    if not button:
        input("Press Enter, then talk: ")
        return
    with open(button, "rb") as events:
        while True:
            _, _, kind, _, value = EVENT.unpack(events.read(EVENT.size))
            if kind == EV_KEY and value == 1:  # a key went down
                return


def record(seconds: int, device: str) -> bytes:
    """Records `seconds` of 16 kHz mono 16-bit audio with arecord; the WAV's bytes."""
    command = ["arecord", "-q", "-f", "S16_LE", "-r", str(RATE), "-c", "1", "-d", str(seconds), "-t", "wav"]
    if device:
        command += ["-D", device]
    return subprocess.run(command + ["-"], check=True, capture_output=True).stdout


def play(wav: bytes, device: str) -> None:
    """Plays a WAV with aplay (through a file only this user can read, removed after)."""
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as out:
        out.write(wav)
    try:
        subprocess.run(["aplay", "-q"] + (["-D", device] if device else []) + [out.name], check=False)
    finally:
        os.remove(out.name)


def run(server: str, button: str, seconds: int, mic: str, speaker: str) -> None:
    """The loop: wait for the trigger, record, send, say her answer; a dropped connection is said and retried."""
    with open(KEY_FILE) as kept:
        key = kept.read().strip()
    while True:
        wait_for_trigger(button)
        try:
            answer = _call(server, "/api/pocket/v1/voice", record(seconds, mic), key, "audio/wav")
        except (urllib.error.URLError, OSError) as problem:
            print(f"Couldn't reach MIA: {problem}", file=sys.stderr)
            continue
        print(f"> {answer.get('transcript', '')}\n< {answer.get('reply', '')}", flush=True)
        if answer.get("audio_wav_base64"):
            play(base64.b64decode(answer["audio_wav_base64"]), speaker)


def main(argv: list[str] | None = None) -> None:
    """The command line: `pair` once, then `run`."""
    parser = argparse.ArgumentParser(description="MIA's speaker program (DEC-0316)")
    parser.add_argument("command", choices=("pair", "run"))
    parser.add_argument("--server", required=True, help="MIA Pocket's address on the home network")
    parser.add_argument("--name", default="Echo", help="what the Sign-ins page calls it")
    parser.add_argument("--button", default="", help="the button's /dev/input/eventN; Enter when none")
    parser.add_argument("--seconds", type=int, default=6, help="how long to listen after the trigger")
    parser.add_argument("--mic", default="", help="arecord's -D device")
    parser.add_argument("--speaker", default="", help="aplay's -D device")
    args = parser.parse_args(argv)
    if args.command == "pair":
        pair(args.server, args.name)
    else:
        run(args.server, args.button, args.seconds, args.mic, args.speaker)


if __name__ == "__main__":
    main()
