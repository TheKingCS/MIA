"""
tools.qa_engine.common
======================

Shared helpers for the phase-2 acceptance checks (QA only; nothing here edits MIA's code).

What it does: says where everything is (the MIA checkout under test, the Python that runs it, where results go,
where throwaway MIA homes go), sets up a throwaway MIA_HOME with profiles and settings in a child process, starts
MIA's real headless runtime, talks to its HTTP API, reads a store file the way MIA opens it (``read_store``, sealed
or plain), and writes each check's result file and RESULT line.

How: the MIA checkout tested is the repository this package is in (``Path(__file__).resolve().parents[2]``), or
``QA_MIA_ROOT`` when set; results go to ``docs/qa/engine/<TEST-ID>.json`` in this package's repository, or to
``QA_OUT``; the Python is ``sys.executable`` unless ``QA_PYTHON`` is set; MIA homes are made under one fresh
``tempfile.mkdtemp()`` folder per process (``temp_root()``), never inside the repository. Every MIA process is
started with ``PYTHONPATH`` set to the tested checkout, so it imports MIA's code from there.
"""
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parents[2]  # the repository this package is in
MIA_ROOT = Path(os.environ.get("QA_MIA_ROOT") or PKG_ROOT).resolve()  # the MIA checkout under test
WT = str(MIA_ROOT)
PY = os.environ.get("QA_PYTHON") or sys.executable
OUT = Path(os.environ.get("QA_OUT") or PKG_ROOT / "docs" / "qa" / "engine")
STUB_OLLAMA = Path(__file__).resolve().with_name("stub_ollama.py")
_TEMP_ROOT = []


def temp_root():
    """The one fresh temporary folder (``tempfile.mkdtemp()``) this process puts its throwaway MIA homes in, made on
    first use and never inside the repository."""
    if not _TEMP_ROOT:
        _TEMP_ROOT.append(Path(tempfile.mkdtemp(prefix="mia_qa_engine_")))
    return _TEMP_ROOT[0]


def mia_on_path():
    """For a check that imports MIA in its own process: puts the tested checkout first on sys.path, so ``core`` and
    the rest of MIA come from QA_MIA_ROOT, not from the repository this package is in."""
    if sys.path[:1] != [WT]:
        sys.path.insert(0, WT)


def env_for(home):
    """The environment for a MIA child process on this MIA_HOME: offscreen Qt, MIA imported from the tested
    checkout, unbuffered output, and no proxy (everything it talks to is on 127.0.0.1)."""
    e = dict(os.environ)
    e.update({"MIA_HOME": str(home), "QT_QPA_PLATFORM": "offscreen", "PYTHONPATH": WT, "PYTHONUNBUFFERED": "1"})
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy"):
        e.pop(k, None)
    e["NO_PROXY"] = e["no_proxy"] = "127.0.0.1,localhost"
    return e


def free_port():
    """A TCP port on 127.0.0.1 that is free right now."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def run_py(home, code, timeout=180):
    """Runs a python snippet in a fresh process on this MIA_HOME; returns (rc, stdout, stderr)."""
    p = subprocess.run([PY, "-c", code], cwd=WT, env=env_for(home), capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


STORE_READER = r'''
import sys
from core.at_rest import open_text
sys.stdout.write(open_text(sys.argv[1]))
'''


def read_store(home, path):
    """A store file's text as MIA reads it (core.at_rest.open_text: a sealed file opened with that MIA_HOME's own
    key, a plain one as it is), read in a fresh process on `home`, so a check judges what MIA would load; None when
    the file isn't there or can't be opened."""
    path = Path(path)
    if not path.exists():
        return None
    p = subprocess.run([PY, "-c", STORE_READER, str(path)], cwd=WT, env=env_for(home), capture_output=True,
                       text=True, timeout=120)
    return p.stdout if p.returncode == 0 else None


SETUP = r'''
import json, logging, sys
logging.disable(logging.CRITICAL)
from core.config_manager import ConfigManager
from core.core_runtime import build_core_context
from core.event_bus import EventBus
c = build_core_context(ConfigManager(), EventBus())
spec = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
out = []
for name, email, pw in spec.get("profiles", []):
    p = c.profiles.create_profile(name, password=pw, email=email, make_active=not out)
    out.append(p.profile_id)
for k, v in spec.get("config", {}).items():
    c.config.set(k, v)
c.config.save()
print(json.dumps(out))
'''


def setup_home(home, profiles=(), config=None):
    """Makes the profiles (name, email, password; the first made active) and saves the settings on this MIA_HOME,
    in a child process through MIA's own core context; returns the new profile ids."""
    p = subprocess.run([PY, "-c", SETUP, json.dumps({"profiles": list(profiles), "config": config or {}})], cwd=WT,
                       env=env_for(home), capture_output=True, text=True, timeout=180)
    if p.returncode != 0:
        raise RuntimeError("setup failed: " + p.stderr[-2000:])
    return json.loads(p.stdout.strip().splitlines()[-1])


def start_runtime(home, logfile):
    """Starts MIA's own headless runtime (`python -m core.runtime`) in a child process."""
    f = open(logfile, "ab")
    return subprocess.Popen([PY, "-m", "core.runtime"], cwd=WT, env=env_for(home), stdout=f, stderr=subprocess.STDOUT,
                            start_new_session=True)


def http(method, url, body=None, token=None, timeout=30, raw=None, headers=None):
    """One HTTP request with no proxy: a JSON body (or raw bytes), an optional bearer token; returns (status, the
    JSON answer or None)."""
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    h = {"Content-Type": "application/json"} if raw is None else {}
    if token:
        h["Authorization"] = f"Bearer {token}"
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(req, timeout=timeout) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"null")
        except ValueError:
            return e.code, None


def wait_port(port, proc, seconds=90):
    """Waits until something answers on 127.0.0.1:port; False if the process died first or time ran out."""
    end = time.time() + seconds
    while time.time() < end:
        if proc is not None and proc.poll() is not None:
            return False
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                return True
        except OSError:
            time.sleep(0.3)
    return False


def login(port, who, pw):
    """Signs in through /api/login; returns (status, answer)."""
    return http("POST", f"http://127.0.0.1:{port}/api/login", {"profile_id": who, "password": pw})


def kill(proc):
    """SIGKILLs the process's whole group (if still running) and reaps it."""
    if proc.poll() is None:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    proc.wait(timeout=30)


def stop(proc):
    """Stops the process's group with SIGTERM, falling back to kill() after 40 s."""
    if proc.poll() is None:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
            proc.wait(timeout=40)
        except (ProcessLookupError, subprocess.TimeoutExpired):
            kill(proc)


def json_files_ok(home):
    """Every .json file under MIA_HOME/data parses; returns (count, [bad paths])."""
    bad, n = [], 0
    for p in Path(home, "data").rglob("*.json"):
        n += 1
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            bad.append(f"{p.relative_to(home)}: {type(e).__name__}: {str(e)[:80]}")
    return n, bad


def leftovers(home):
    """Temp files left by atomic writes (names atomic_write uses for its temp file)."""
    return [str(p.relative_to(home)) for p in Path(home, "data").rglob("*") if p.is_file() and
            (p.name.endswith(".tmp") or ".tmp" in p.suffixes or p.name.startswith(".tmp"))]


def finish(test_id, status, sentence, seen, details):
    """Writes OUT/<test_id>.json and prints the RESULT line."""
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{test_id}.json").write_text(json.dumps({"id": test_id, "status": status, "seen": seen, "details": details},
                                                    indent=2, default=str))
    print(f"RESULT {test_id} {status} {sentence}")
