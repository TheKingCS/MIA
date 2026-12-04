"""
tests.test_pocket_client_sim
==============================

MIA Pocket's own C link code (devices/pocket/firmware/src: net.c, json.c, store.c, link.c, unchanged) built for this
computer (firmware/host: a stand-in for libctru's header, and link_sim.c driving it like the app's buttons) and run
against MIA's real server over a real socket (DEC-0299): it pairs by the code a person approves, reads the home
screen, sends a message and shows the answer, reads the quest journal and the greenhouse, starts again from the key it saved, and erases the key when MIA says
the device was reported lost. The 3DS's graphics aren't in it; that is the emulator's and the console's to show.
Skipped where there's no C compiler (the MSYS2 gcc on Zac's PC, any gcc on Linux).
"""

from __future__ import annotations

import os
import shutil
import socket
import subprocess
import threading
import time
from pathlib import Path

import pytest

from core import linked_devices, pocket_pairing
from tests.test_server_app import _FakeLLM, _FakeVoice, _profile_id, context  # noqa: F401  (the fixture)

FIRMWARE = Path(__file__).resolve().parent.parent / "devices" / "pocket" / "firmware"
MSYS_GCC = Path(r"C:\msys64\usr\bin\gcc.exe")


def _gcc() -> str:
    """A C compiler that gives POSIX sockets: MSYS2's own gcc on Windows (MinGW's has no poll()), else any gcc."""
    if os.name == "nt":
        return str(MSYS_GCC) if MSYS_GCC.exists() else ""
    return shutil.which("gcc") or ""


def _free_port() -> int:
    """A port nothing listens on."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _env() -> dict:
    """The environment for gcc and the program: MSYS2's runtime on the PATH on Windows."""
    env = dict(os.environ)
    if os.name == "nt":
        env["PATH"] = str(MSYS_GCC.parent) + os.pathsep + env.get("PATH", "")
    return env


def _build(out_dir: Path) -> Path:
    """Compiles link_sim with the firmware's link files; the program's path."""
    exe = out_dir / ("link_sim.exe" if os.name == "nt" else "link_sim")
    sources = [FIRMWARE / "host" / "link_sim.c"] + [FIRMWARE / "src" / f"{n}.c" for n in ("link", "net", "json", "store")]
    done = subprocess.run([_gcc(), "-std=gnu11", "-Wall", "-Wextra", "-Werror", "-O1",
                           f"-I{(FIRMWARE / 'host').as_posix()}", "-DMIA_HOST_BUILD",
                           *(s.as_posix() for s in sources), "-o", exe.as_posix()],
                          capture_output=True, text=True, env=_env(), timeout=120)
    assert done.returncode == 0, done.stderr
    return exe


def _serve(app, port: int):
    """MIA's server on loopback in a thread, the way core/phone_server.py runs it; the uvicorn server."""
    import uvicorn

    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning", log_config=None))
    threading.Thread(target=server.run, daemon=True).start()
    deadline = time.monotonic() + 10
    while not server.started and time.monotonic() < deadline:
        time.sleep(0.05)
    assert server.started
    return server


def _line(proc, word: str) -> str:
    """The program's next line, which must start with `word`; the rest of it."""
    line = proc.stdout.readline().rstrip("\r\n")
    assert line.startswith(word + " "), (line, proc.stderr.read() if proc.poll() is not None else "")
    return line[len(word) + 1:]


@pytest.mark.skipif(not _gcc(), reason="no C compiler with POSIX sockets here")
def test_the_3ds_link_code_pairs_talks_and_erases_against_the_real_server(context, tmp_path):  # noqa: F811
    """The whole flow (pairing, status, chat, the quest journal, the greenhouse, a restart, erasure when lost), the
    3DS's C code on one side and MIA's server on the other."""
    import server.app as server_app_module

    pocket_pairing._reset()
    context.voice, context.llm = _FakeVoice(), _FakeLLM()
    exe = _build(tmp_path)
    port = _free_port()
    server = _serve(server_app_module.create_app(context), port)
    try:
        proc = subprocess.Popen([str(exe), f"127.0.0.1:{port}", "what time is it?"], cwd=tmp_path, env=_env(),
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    except OSError as problem:  # Windows' Smart App Control may refuse a just-built, unsigned program: never bypassed
        server.should_exit = True
        if getattr(problem, "winerror", None) == 4551:
            pytest.skip("Windows' Application Control blocked the just-built test program (Smart App Control)")
        raise
    try:
        code = _line(proc, "CODE")
        assert len(code) == 6 and code.isdigit()
        pocket_pairing.approve(context.config, code, _profile_id(context))  # a person says yes on the PC
        mine = server_app_module.view_for(context, _profile_id(context)).missions
        gate = mine.add_mission("Fix the gate", profile_id=_profile_id(context))
        mine.add_objective(gate.mission_id, "Buy two hinges", "tally", 2)
        proc.stdin.write("go\n")
        proc.stdin.flush()
        assert _line(proc, "LINKED").startswith("4 ")  # LINK_ONLINE, with his name read from /status
        _line(proc, "TODAY")
        assert _line(proc, "REPLY").startswith("It's ")  # answered in code by MIA's turn, shown on the 3DS
        count, first, objective = _line(proc, "MISSIONS").split("|")
        assert int(count) >= 1 and first == "Fix the gate" and objective == "Buy two hinges"  # the quest journal
        assert _line(proc, "HOMESTEAD").startswith("0|I haven't heard")  # no greenhouse node yet, said plainly
        assert "key=" in (tmp_path / "simstore" / "3ds" / "mia-pocket" / "link.txt").read_text()
        assert _line(proc, "RELOADED") == "4"  # a fresh start: the saved key still reaches MIA
        profile = _profile_id(context)
        device = next(d for d in linked_devices.listed(context.config, profile) if d.get("kind") == "pocket")
        assert linked_devices.mark_lost(context.config, profile, device["id"])  # reported lost on the PC
        proc.stdin.write("go\n")
        proc.stdin.flush()
        state, rest = _line(proc, "AFTER").split(" ", 1)
        key, error = rest.split("|", 1)
        assert state == "1" and key == "" and "reported lost" in error  # LINK_NOT_PAIRED, the key erased
        assert proc.wait(timeout=20) == 0
    finally:
        if proc.poll() is None:
            proc.kill()
        server.should_exit = True
        pocket_pairing._reset()
