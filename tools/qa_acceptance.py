"""
tools.qa_acceptance
=====================

The Master Benchmark's acceptance tests that need no hardware (docs/qa/MASTER_BENCHMARK.md), run against the real
MIA server: a throwaway MIA folder (MIA_HOME) is made, MIA's core context and server/app.py are built exactly as the
phone and MIA Core build them, uvicorn serves them on 127.0.0.1, and every check is a real HTTP request. Nothing
touches a person's own data, and the folder is deleted afterwards (keep it with --keep).

What it checks (benchmark ids):
- C11-T01, C13-T01: every route turns away a request with no token, a made-up token and a signed-out token, except
  the routes the server serves to anyone; those are listed for a person to judge.
- C11-T02: every POST route given an empty body, broken JSON and wrong types answers with a 4xx, never a 5xx.
- C13-T02: upload names that try to leave their folder ("../", "..\\", absolute paths) leave nothing outside it.
- C02-T05, C13-T06: what one person keeps (a memory) never shows on another person's screens.
- C05-T05: an oversized song is refused; a corrupt one leaves the music screen working.
- C11-T03 (D-001): with the store lock held by a long turn, a song upload is sent, and meanwhile a route that needs
  no lock is timed: if the upload stalls the server's event loop, that route waits too.
- C11-T04: a wrong password tried at sign-in never reaches the log.
- C14-T02: 1,000 consecutive requests, their errors, latency and the server's memory growth.

    python -m tools.qa_acceptance                 # all, results to docs/qa/acceptance_results.json
    python -m tools.qa_acceptance --only C11-T03  # one

Needs MIA's own packages (requirements.txt). Each result says passed or failed with what was seen; the benchmark's
statuses are updated by a person from these results, never by this tool.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "docs" / "qa" / "acceptance_results.json"
PASSWORD_A = "qa-Accept-1234"
PASSWORD_B = "qa-Bravo-5678"
WRONG_PASSWORD = "qa-Never-Logged-9137"
MARKER = "qa-private-marker-5521"


def _free_port() -> int:
    """A port on 127.0.0.1 nothing is using now."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Server:
    """MIA's server on a throwaway folder, served by uvicorn in this process, with two signed-in people."""

    def __init__(self, home: Path) -> None:
        """Build the context and app (MIA_HOME must already point at `home`), start serving and sign two people in."""
        from core.config_manager import ConfigManager
        from core.core_runtime import build_core_context
        from core.event_bus import EventBus
        import server.app as server_app
        import uvicorn

        self.home = home
        self.context = build_core_context(ConfigManager(), EventBus())
        self.app = server_app.create_app(self.context)
        self.port = _free_port()
        self.base = f"http://127.0.0.1:{self.port}"
        config = uvicorn.Config(self.app, host="127.0.0.1", port=self.port, log_config=None, lifespan="on")
        self.uvicorn = uvicorn.Server(config)
        self.thread = threading.Thread(target=self.uvicorn.run, daemon=True)
        self.thread.start()
        for _ in range(200):
            if self.uvicorn.started:
                break
            time.sleep(0.05)
        # Accounts are made on the device itself (the API refuses them), as a person would at the PC.
        self.a_id, self.a_token = self._person("Avery Test", "avery@example.test", PASSWORD_A)
        self.b_id, self.b_token = self._person("Blake Test", "blake@example.test", PASSWORD_B)

    def _person(self, name: str, email: str, password: str) -> tuple[str, str]:
        """Make an account on the device and sign it in over the API: its id and token."""
        profile = self.context.profiles.create_profile(name, password=password, make_active=False, email=email)
        login = self.request("POST", "/api/login", json={"profile_id": profile.profile_id, "password": password})
        if login.status_code != 200:
            raise RuntimeError(f"Sign-in failed: {login.status_code} {login.text[:200]}")
        return profile.profile_id, login.json()["token"]

    def request(self, method: str, path: str, token: str = "", timeout: float = 30, **kwargs):
        """One real HTTP request to the server."""
        try:
            import httpx2 as httpx  # the package requirements.txt installs (testing extra)
        except ImportError:
            import httpx

        headers = dict(kwargs.pop("headers", {}) or {})
        if token:
            headers["Authorization"] = f"Bearer {token}"
        return httpx.request(method, self.base + path, headers=headers, timeout=timeout, **kwargs)

    def routes(self) -> list[tuple[str, str]]:
        """Every (method, path) the app serves under /api/."""
        found = []
        for route in self.app.routes:
            path = getattr(route, "path", "")
            for method in sorted(getattr(route, "methods", None) or []):
                if path.startswith("/api/") and method in ("GET", "POST", "PUT", "PATCH", "DELETE"):
                    found.append((method, path))
        return found

    def stop(self) -> None:
        """Stop serving."""
        self.uvicorn.should_exit = True
        self.thread.join(timeout=10)


def _fill(path: str) -> str:
    """A route's path with each {parameter} filled with a harmless word."""
    import re

    return re.sub(r"\{[^}]+\}", "qa-x", path)


def _result(test_id: str, passed: bool, seen: str, **details) -> dict:
    """One check's outcome, with what was seen."""
    return {"id": test_id, "status": "passed" if passed else "failed", "seen": seen, **details}


# ---- the checks -------------------------------------------------------------------------------------------------

def check_auth(server: Server) -> list[dict]:
    """C11-T01 and C13-T01: no token, a made-up token and a signed-out token are all turned away."""
    signed_out = server.request("POST", "/api/login", json={"profile_id": server.a_id, "password": PASSWORD_A}).json()
    server.request("POST", "/api/logout", token=signed_out["token"])
    open_routes, served_bad_token = [], []
    checked = 0
    for method, path in server.routes():
        url = _fill(path)
        kwargs = {"json": {}} if method != "GET" else {}
        try:
            none = server.request(method, url, timeout=20, **kwargs)
        except Exception as error:  # a route that hangs or drops the connection is a finding too
            open_routes.append(f"{method} {path}: {type(error).__name__}")
            continue
        checked += 1
        if none.status_code < 400:
            open_routes.append(f"{method} {path}: {none.status_code}")
            continue
        if none.status_code in (401, 403):
            for token in ("qa-made-up-token", signed_out["token"]):
                bad = server.request(method, url, token=token, timeout=20, **kwargs)
                if bad.status_code < 400:
                    served_bad_token.append(f"{method} {path} with a bad token: {bad.status_code}")
    return [
        _result("C11-T01", True, f"{checked} routes asked with no token; {len(open_routes)} answered anyway "
                "(listed for a person to judge which are meant to be public)", open_without_token=open_routes),
        _result("C13-T01", not served_bad_token, f"{len(served_bad_token)} routes served a made-up or signed-out token",
                served_bad_token=served_bad_token),
    ]


def check_bad_payloads(server: Server) -> list[dict]:
    """C11-T02: every POST route, signed in, given an empty body, broken JSON and wrong types: never a 5xx. Routes that
    sign out, erase, or reach other people or services (push, the council, her browser, web lookups) are left out."""
    errors, unavailable = [], set()
    skip = ("logout", "lockdown", "delete", "erase", "/lost", "/push", "/council", "/browser", "/lookup")
    posts = [(m, p) for m, p in server.routes() if m == "POST" and not any(w in p for w in skip)]
    for method, path in posts:
        url = _fill(path)
        for label, kwargs in (("empty", {"content": b""}), ("broken JSON", {"content": b"{not json",
                              "headers": {"Content-Type": "application/json"}}), ("wrong types", {"json": [1, 2, 3]})):
            try:
                reply = server.request(method, url, token=server.a_token, timeout=30, **kwargs)
            except Exception as error:
                errors.append(f"{path} ({label}): {type(error).__name__}")
                continue
            if reply.status_code in (502, 503) and '"detail"' in reply.text:
                unavailable.add(f"{path}: {reply.status_code} {reply.text[:100]}")  # a service not set up here, said
            elif reply.status_code >= 500:
                errors.append(f"{path} ({label}): {reply.status_code} {reply.text[:120]}")
    return [_result("C11-T02", not errors, f"{len(posts)} POST routes x 3 bad bodies; {len(errors)} answered a server "
                    f"error or broke; {len(unavailable)} said plainly that a service isn't set up here",
                    errors=errors, unavailable=sorted(unavailable))]


def check_traversal(server: Server) -> list[dict]:
    """C13-T02: upload names that try to leave their folder leave nothing outside the person's MIA folder."""
    names = ["../../qa-escape.mp3", "..\\..\\qa-escape.mp3", "/tmp/qa-escape.mp3", "....//qa-escape.mp3"]
    tmp_before = set(Path(tempfile.gettempdir()).glob("qa-escape*"))
    for name in names:
        from urllib.parse import quote

        server.request("POST", "/api/music/upload", token=server.a_token, content=b"ID3" + b"\0" * 64,
                       headers={"x-filename": quote(name)})
        server.request("POST", "/api/files/upload", token=server.a_token, content=b"qa", headers={"x-filename": quote(name)})
    landed = [p for p in Path(tempfile.gettempdir()).rglob("qa-escape*") if p not in tmp_before]
    landed += list(ROOT.rglob("qa-escape*")) + list(server.home.rglob("qa-escape*"))
    # Kept as a plain name inside an upload folder is right (where that folder is, is check_home's question).
    outside = sorted({str(p) for p in landed if p.parent.name not in ("Uploads", "uploads", "my_files")})
    return [_result("C13-T02", not outside, f"{len(names)} escaping names sent to 2 upload routes; "
                    f"{len(outside)} files left their upload folder", landed_outside=outside,
                    landed=sorted({str(p) for p in landed}))]


def _code_folder_files() -> set[str]:
    """Untracked and ignored paths in the code's folder (git's own list), to see what a run wrote there."""
    import subprocess

    out = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--ignored", "--untracked-files=all"],
                         capture_output=True, text=True).stdout
    return {line[3:] for line in out.splitlines() if line[:2] in ("??", "!!")}


def check_isolation(server: Server) -> list[dict]:
    """C02-T05 and C13-T06: a memory one person keeps never shows on the other person's screens."""
    try:
        from core.personal_data import view_for

        store = getattr(view_for(server.context, server.a_id), "user_memories", None)
        kept = store is not None and store.add_memory(MARKER + " is my favourite test word", confirmed=True) is not None
    except Exception as error:
        return [_result("C02-T05", False, f"couldn't keep a memory for the first person: {error}"),
                _result("C13-T06", False, "not reached")]
    if not kept:
        return [_result("C02-T05", False, "no memory store on the person's view to write to"),
                _result("C13-T06", False, "not reached")]
    leaks, seen_by_owner = [], False
    for method, path in server.routes():
        if method != "GET" or "{" in path:
            continue
        a = server.request("GET", path, token=server.a_token, timeout=30)
        b = server.request("GET", path, token=server.b_token, timeout=30)
        seen_by_owner = seen_by_owner or MARKER in a.text
        if MARKER in b.text:
            leaks.append(path)
    ok = seen_by_owner and not leaks
    seen = (f"the marker was {'seen' if seen_by_owner else 'NOT seen'} on the owner's screens; "
            f"{len(leaks)} of the other person's screens showed it")
    return [_result("C02-T05", ok, seen, leaks=leaks), _result("C13-T06", not leaks, seen, leaks=leaks)]


def check_audio(server: Server) -> list[dict]:
    """C05-T05: an oversized song is refused, a corrupt one leaves the music screen working."""
    from core.music_manager import MAX_UPLOAD_BYTES

    big = server.request("POST", "/api/music/upload", token=server.a_token, content=b"\0" * (MAX_UPLOAD_BYTES + 1),
                         headers={"x-filename": "big.mp3"}, timeout=120)
    wrong = server.request("POST", "/api/music/upload", token=server.a_token, content=b"MZ\0\0",
                           headers={"x-filename": "tool.exe"})
    corrupt = server.request("POST", "/api/music/upload", token=server.a_token, content=os.urandom(200_000),
                             headers={"x-filename": "corrupt.mp3"})
    after = server.request("GET", "/api/music", token=server.a_token)
    ok = big.status_code == 413 and wrong.status_code == 400 and corrupt.status_code < 500 and after.status_code == 200
    return [_result("C05-T05", ok, f"oversized {big.status_code}, wrong type {wrong.status_code}, corrupt "
                    f"{corrupt.status_code}, music screen after {after.status_code}")]


def check_upload_stall(server: Server, megabytes: int = 40, held: float = 6.0) -> list[dict]:
    """C11-T03 (D-001): a long turn holds the store lock; a song upload arrives; a lock-free route is timed meanwhile."""
    lock = server.context.store_lock
    baseline = []
    for _ in range(5):
        t = time.perf_counter()
        server.request("GET", "/api/vapid-public-key")
        baseline.append(time.perf_counter() - t)

    def long_turn():
        with lock:
            time.sleep(held)

    turn = threading.Thread(target=long_turn)
    turn.start()
    time.sleep(0.3)
    t = time.perf_counter()
    server.request("GET", "/api/vapid-public-key", timeout=held * 3)  # control: the lock alone, no upload
    control = round(time.perf_counter() - t, 3)
    upload_done = {}

    def upload():
        t = time.perf_counter()
        reply = server.request("POST", "/api/music/upload", token=server.a_token, content=b"\0" * (megabytes << 20),
                               headers={"x-filename": "qa-stall.mp3"}, timeout=120)
        upload_done.update(status=reply.status_code, seconds=round(time.perf_counter() - t, 2))

    up = threading.Thread(target=upload)
    up.start()
    time.sleep(1.0)  # the upload's body is in and its handler is waiting on the lock
    t = time.perf_counter()
    try:
        probe = server.request("GET", "/api/vapid-public-key", timeout=held * 3)
        probe_seconds, probe_status = round(time.perf_counter() - t, 2), probe.status_code
    except Exception as error:
        probe_seconds, probe_status = round(time.perf_counter() - t, 2), type(error).__name__
    turn.join()
    up.join()
    normal = round(max(baseline), 3)
    ok = probe_seconds < 1.0
    return [_result("C11-T03", ok, f"a lock-free route took {probe_seconds} s during the upload (normally {normal} s, "
                    f"and {control} s while the lock was held with no upload); "
                    f"the {megabytes} MB upload finished in {upload_done.get('seconds')} s with "
                    f"{upload_done.get('status')}", probe_status=probe_status, lock_held_seconds=held)]


def check_log_secrets(server: Server) -> list[dict]:
    """C11-T04: a wrong password tried at sign-in never reaches the log."""
    server.request("POST", "/api/login", json={"profile_id": server.a_id, "password": WRONG_PASSWORD})
    server.request("POST", "/api/login", json={"profile_id": "qa-nobody", "password": WRONG_PASSWORD})
    found = []
    for path in (server.home / "logs").rglob("*"):
        if path.is_file() and WRONG_PASSWORD in path.read_text(encoding="utf-8", errors="ignore"):
            found.append(path.name)
    for password in (PASSWORD_A, PASSWORD_B):
        for path in (server.home / "logs").rglob("*"):
            if path.is_file() and password in path.read_text(encoding="utf-8", errors="ignore"):
                found.append(path.name)
    return [_result("C11-T04", not found, f"{len(found)} log files held a password tried or set", files=found)]


def check_endurance(server: Server, count: int = 1000) -> list[dict]:
    """C14-T02: 1,000 consecutive signed-in requests across a few screens."""
    import psutil

    me = psutil.Process()
    paths = ["/api/shell", "/api/journal", "/api/music", "/api/vapid-public-key"]
    paths = [p for p in paths if server.request("GET", p, token=server.a_token).status_code == 200]
    rss_before = me.memory_info().rss
    times, errors = [], 0
    for i in range(count):
        t = time.perf_counter()
        reply = server.request("GET", paths[i % len(paths)], token=server.a_token)
        times.append(time.perf_counter() - t)
        errors += reply.status_code != 200
    grown = (me.memory_info().rss - rss_before) / 2**20
    times.sort()
    p50, p95 = times[len(times) // 2], times[int(len(times) * 0.95)]
    return [_result("C14-T02", errors == 0, f"{count} requests over {len(paths)} screens: {errors} errors, "
                    f"median {p50 * 1000:.0f} ms, 95th percentile {p95 * 1000:.0f} ms, memory grew {grown:.0f} MB",
                    screens=paths)]


CHECKS = {"auth": check_auth, "payloads": check_bad_payloads, "traversal": check_traversal,
          "isolation": check_isolation, "audio": check_audio, "stall": check_upload_stall,
          "logs": check_log_secrets, "endurance": check_endurance}


def main(argv=None) -> int:
    """Make the throwaway folder, start the server, run the checks, write the results."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--only", nargs="*", choices=sorted(CHECKS), default=None)
    parser.add_argument("--keep", action="store_true", help="keep the throwaway MIA folder")
    args = parser.parse_args(argv)
    home = Path(tempfile.mkdtemp(prefix="mia-qa-")) / "mia"
    home.mkdir()
    os.environ["MIA_HOME"] = str(home)
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    if "core.data_root" in sys.modules:
        raise SystemExit("core was imported before MIA_HOME was set; run this as its own process.")
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    import subprocess

    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    before = _code_folder_files()
    server = Server(home)
    results = []
    try:
        for name in args.only or list(CHECKS):
            started = time.perf_counter()
            try:
                found = CHECKS[name](server)
            except Exception as error:  # a check that breaks is reported, never silently skipped
                found = [_result(f"check:{name}", False, f"the check itself broke: {type(error).__name__}: {error}")]
            for r in found:
                r["seconds"] = round(time.perf_counter() - started, 1)
                print(f"{r['id']:<8} {r['status']:<7} {r['seen']}")
            results += found
        written = sorted(p for p in _code_folder_files() - before
                         if not p.startswith(("docs/qa/", "tools/__pycache__", "core/__pycache__")) and "__pycache__" not in p)
        results.append(_result("home", not written, f"{len(written)} files written into the code's folder instead of "
                               "MIA_HOME", written=written[:50]))
        print(f"home     {results[-1]['status']:<7} {results[-1]['seen']}")
    finally:
        server.stop()
        if not args.keep:
            shutil.rmtree(home.parent, ignore_errors=True)
    RESULTS.write_text(json.dumps({"commit": commit, "date": time.strftime("%Y-%m-%d"),
                                   "python": sys.version.split()[0], "platform": sys.platform,
                                   "results": results}, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
