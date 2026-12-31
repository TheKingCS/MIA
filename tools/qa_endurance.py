"""
tools.qa_endurance
==================

The Master Benchmark's endurance tests, C14-T03 (24 hours with no memory growth) and C14-T04 (72 hours of continuous
operation), run against the real MIA server on the PC (docs/qa/MASTER_BENCHMARK.md). Their pass limits are in
docs/qa/endurance_limits.json, set and committed before the run (docs/qa/ENDURANCE_LIMITS.md says why).

What it does: makes a throwaway MIA folder (MIA_HOME) inside the run folder, and in a child process builds MIA's core
context and server/app.py exactly as tools/qa_acceptance.py does, makes two test people (Avery Test, Blake Test, on
example.test addresses) and serves the app with uvicorn on 127.0.0.1. This process then signs both people in over the
API and sends a steady, light mix: one read of a screen every 2 seconds, and once a minute a save cycle (an expense or
a savings goal proposed and approved through /api/actions, read back on the Money screen, then removed by undo or by a
delete action, and read back as gone). Every 5 minutes it writes a sample: the server process's private memory,
working set, handles, threads and CPU time, the window's requests, failures and response times, the size of the
throwaway data folder, and new error lines in the server's logs. At 24 and 72 hours it writes its own summaries
(summary-24h.*, summary-72h.*), judged against the committed limits.

How it stays out of the way: the server never reaches the live model. Its ``llm.base_url`` points at a tiny stand-in
this process serves on 127.0.0.1, which says it has no models and refuses every generate/chat/embed call (each call is
counted, so the summary shows the model was never used); CUDA_VISIBLE_DEVICES is -1 for the server. Nothing is read
from or written to anyone's own MIA data. It keeps the PC awake with SetThreadExecutionState while it runs (no Windows
setting is changed; Windows drops the request when this process ends). The server is in a Windows job object, so it
ends with this process.

How it ends: at the planned hours; or early, when the server process exits, stops answering for 30 minutes, a file
named STOP appears in the run folder, or this process is interrupted. An early end is written to stopped.json with
when and why, a summary is written, and nothing restarts. If this process itself is killed (a restart, power), it
can't write that, so progress.json carries a heartbeat: ``status`` reports a run whose heartbeat went stale.

    python tools/qa_endurance.py run --code C:/path/to/mia-checkout --out C:/path/to/run-folder
    python tools/qa_endurance.py run --code ... --out ... --hours 0.17 --sample-minutes 1   # a 10-minute trial
    python tools/qa_endurance.py status --out C:/path/to/run-folder
    python tools/qa_endurance.py summarize --out C:/path/to/run-folder    # judge what was captured so far
    (to stop a run: create a file named STOP in the run folder)

Needs the Python that runs MIA (its requirements, plus psutil). Results are for a person to record in the benchmark;
this tool never edits benchmark.json.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import socket
import statistics
import subprocess
import sys
import threading
import time
import traceback
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parent.parent
LIMITS_FILE = REPO / "docs" / "qa" / "endurance_limits.json"
PEOPLE = [("Avery Test", "avery@example.test", "qa-Endure-1234"), ("Blake Test", "blake@example.test", "qa-Endure-5678")]
READS = ["/api/shell", "/api/state", "/api/today", "/api/journal", "/api/money", "/api/kitchen", "/api/calendar",
         "/api/notifications", "/api/memories", "/api/projects", "/api/missions", "/api/health", "/api/live/version",
         "/api/finance/summary", "/api/talk/conversations", "/api/dashboard", "/api/inbox", "/api/settings"]
READ_EVERY = 2.0  # seconds between reads
SAVE_EVERY = 60.0  # seconds between save cycles
ERROR_LINE = re.compile(r"\b(ERROR|CRITICAL)\b|Traceback \(most recent call last\)")


def now_iso() -> str:
    """The local time now, to the second, with its UTC offset."""
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def free_port() -> int:
    """A TCP port on 127.0.0.1 that nothing is using right now."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def sha256(path: Path) -> str:
    """The sha256 of a file's bytes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(root: Path, *args: str) -> str:
    """One git command's output in that checkout (empty when git fails)."""
    p = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else ""


def write_json(path: Path, obj) -> None:
    """Writes JSON through a temp file and a rename, so a reader never sees half a file."""
    tmp = path.with_name(path.name + ".part")
    tmp.write_text(json.dumps(obj, indent=1, default=str) + "\n", encoding="utf-8")
    os.replace(tmp, path)


# ---- the server (child process) ----------------------------------------------------------------------------------

def serve(args) -> int:
    """Child process: builds MIA's core context and server on MIA_HOME, makes the two test people, writes the port and
    their ids to the ready file, and serves on 127.0.0.1 until it is ended."""
    code = str(Path(args.code).resolve())
    sys.path[:] = [code] + [p for p in sys.path if Path(p or ".").resolve() != HERE.parent]
    os.chdir(code)
    from core.config_manager import ConfigManager
    from core.core_runtime import build_core_context
    from core.event_bus import EventBus
    import server.app as server_app
    import uvicorn

    context = build_core_context(ConfigManager(), EventBus())
    context.config.set("llm.base_url", args.model_url)  # the stand-in: never the live model
    context.config.save()
    ids = []
    for name, email, password in PEOPLE:
        ids.append(context.profiles.create_profile(name, password=password, make_active=False, email=email).profile_id)
    app = server_app.create_app(context)
    port = free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_config=None, lifespan="on"))

    def announce():
        """Writes the ready file once uvicorn is serving."""
        while not server.started:
            time.sleep(0.1)
        write_json(Path(args.ready), {"port": port, "pid": os.getpid(), "people": ids})

    threading.Thread(target=announce, daemon=True).start()
    server.run()
    return 0


# ---- the model stand-in ------------------------------------------------------------------------------------------

MODEL_HITS: dict[str, int] = {}


class NoModel(BaseHTTPRequestHandler):
    """Answers as a model server with no models: lists none, refuses every generate/chat/embed call; counts hits."""

    def _answer(self, code: int, obj) -> None:
        """Sends obj as JSON with this status, and counts the request by method and path."""
        key = f"{self.command} {self.path.split('?')[0]}"
        MODEL_HITS[key] = MODEL_HITS.get(key, 0) + 1
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        """/api/tags and /api/ps list no models; /api/version answers; anything else is 404."""
        path = self.path.split("?")[0]
        if path in ("/api/tags", "/api/ps"):
            self._answer(200, {"models": []})
        elif path == "/api/version":
            self._answer(200, {"version": "0.0.0-qa-no-model"})
        else:
            self._answer(404, {"error": "not found"})

    def do_POST(self):
        """Every POST (chat, generate, embed, show, pull) is refused: there is no model in this run."""
        length = int(self.headers.get("Content-Length") or 0)
        if length:
            self.rfile.read(length)
        self._answer(503, {"error": "no model in this QA endurance run"})

    def log_message(self, *args):
        """Quiet: hits are counted, not printed."""


def start_model_standin() -> str:
    """Serves NoModel on a free 127.0.0.1 port in a daemon thread; its URL."""
    port = free_port()
    httpd = ThreadingHTTPServer(("127.0.0.1", port), NoModel)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{port}"


# ---- Windows helpers ---------------------------------------------------------------------------------------------

def keep_awake(on: bool) -> None:
    """Asks Windows not to sleep while this process runs (ES_CONTINUOUS | ES_SYSTEM_REQUIRED), or drops the ask. No
    setting is changed; Windows forgets the ask when the process ends. The display may still turn off."""
    if sys.platform == "win32":
        import ctypes

        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (0x00000001 if on else 0))


def kill_with_me(pid: int) -> None:
    """Puts a process in a job object that ends it when this process ends (JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE), so a
    killed run never leaves a server behind. Best effort: logged by the caller if it fails."""
    if sys.platform != "win32":
        return
    import ctypes
    from ctypes import wintypes

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)

    class BASIC(ctypes.Structure):
        """JOBOBJECT_BASIC_LIMIT_INFORMATION."""
        _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                    ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                    ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                    ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
                    ("SchedulingClass", wintypes.DWORD)]

    class IO(ctypes.Structure):
        """IO_COUNTERS."""
        _fields_ = [(n, ctypes.c_uint64) for n in ("r_ops", "w_ops", "o_ops", "r_bytes", "w_bytes", "o_bytes")]

    class EXTENDED(ctypes.Structure):
        """JOBOBJECT_EXTENDED_LIMIT_INFORMATION."""
        _fields_ = [("Basic", BASIC), ("Io", IO), ("ProcessMemoryLimit", ctypes.c_size_t),
                    ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t),
                    ("PeakJobMemoryUsed", ctypes.c_size_t)]

    k32.CreateJobObjectW.restype = wintypes.HANDLE
    k32.OpenProcess.restype = wintypes.HANDLE
    job = k32.CreateJobObjectW(None, None)
    info = EXTENDED()
    info.Basic.LimitFlags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    if not k32.SetInformationJobObject(wintypes.HANDLE(job), 9, ctypes.byref(info), ctypes.sizeof(info)):
        raise OSError(ctypes.get_last_error(), "SetInformationJobObject")
    handle = k32.OpenProcess(0x0001 | 0x0100, False, pid)  # PROCESS_TERMINATE | PROCESS_SET_QUOTA
    if not k32.AssignProcessToJobObject(wintypes.HANDLE(job), wintypes.HANDLE(handle)):
        raise OSError(ctypes.get_last_error(), "AssignProcessToJobObject")
    kill_with_me.jobs = getattr(kill_with_me, "jobs", []) + [job]  # held for this process's life; at exit they end


# ---- the client --------------------------------------------------------------------------------------------------

class Client:
    """Signed-in HTTP requests to the server, each timed and judged."""

    def __init__(self, port: int, timeout: float) -> None:
        """No proxy, 127.0.0.1 only."""
        self.base = f"http://127.0.0.1:{port}"
        self.timeout = timeout
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self.tokens: dict[str, str] = {}

    def raw(self, method: str, path: str, body=None, token: str = ""):
        """One request: (status or None, body bytes, seconds, error text)."""
        data = json.dumps(body).encode() if body is not None else None
        headers = {"Content-Type": "application/json"} if data is not None else {}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        req = urllib.request.Request(self.base + path, data=data, method=method, headers=headers)
        started = time.perf_counter()
        try:
            with self.opener.open(req, timeout=self.timeout) as reply:
                return reply.status, reply.read(), time.perf_counter() - started, ""
        except urllib.error.HTTPError as e:
            return e.code, e.read() or b"", time.perf_counter() - started, ""
        except Exception as e:  # noqa: BLE001 - a timeout or a dropped connection is a result too
            return None, b"", time.perf_counter() - started, f"{type(e).__name__}: {e}"[:200]

    def login(self, who: str) -> bool:
        """Signs a test person in over /api/login; True when a token came back."""
        password = dict((pid, pw) for pid, pw in self.passwords)[who]
        status, body, _, _ = self.raw("POST", "/api/login", {"profile_id": who, "password": password})
        if status == 200:
            self.tokens[who] = json.loads(body)["token"]
            return True
        return False


def find_id(obj, marker: str):
    """The id of the record holding `marker` in a screen's JSON: a dict with a value equal to the marker and a key
    ending in 'id' (entry_id, goal_id, id), searched depth first; None when there is none."""
    if isinstance(obj, dict):
        if marker in [v for v in obj.values() if isinstance(v, str)]:
            for key in ("entry_id", "goal_id", "id"):
                if isinstance(obj.get(key), str):
                    return obj[key]
        for v in obj.values():
            found = find_id(v, marker)
            if found:
                return found
    elif isinstance(obj, list):
        for v in obj:
            found = find_id(v, marker)
            if found:
                return found
    return None


class Run:
    """One endurance run: the server child, the load, the samples, the summaries, and how it ended."""

    def __init__(self, args) -> None:
        """Paths and settings; nothing is started yet."""
        self.args = args
        self.out = Path(args.out).resolve()
        self.code = Path(args.code).resolve()
        self.limits = json.loads(LIMITS_FILE.read_text(encoding="utf-8"))
        self.sample_every = (args.sample_minutes or self.limits["sample_minutes"]) * 60
        self.hours = args.hours
        self.proc = None
        self.server_pid = None
        self.client = None
        self.window = self._new_window()
        self.totals = {"requests": 0, "failures": 0, "saves": 0, "save_mismatches": 0, "relogins": 0,
                       "server_error_lines": 0}
        self.failing_since = None  # when the current run of all-failing requests began
        self.worst_failing_s = 0.0
        self.last_success = time.time()
        self.offsets: dict[str, int] = {}
        self.error_examples: list[str] = []
        self.pauses: list[dict] = []
        self.save_n = 0
        self.summaries_done: set[int] = set()

    # -- logging --
    def log(self, text: str) -> None:
        """One line in run.log (and on stdout)."""
        line = f"{now_iso()}  {text}"
        print(line, flush=True)
        with open(self.out / "run.log", "a", encoding="utf-8") as f:
            f.write(line + "\n")

    @staticmethod
    def _new_window() -> dict:
        """Counters for one sample window."""
        return {"requests": 0, "failures": 0, "saves": 0, "save_mismatches": 0, "lat_ms": []}

    def _failure(self, what: str, detail: str) -> None:
        """Counts one failed request and keeps it in failures.jsonl."""
        self.window["failures"] += 1
        self.totals["failures"] += 1
        with open(self.out / "failures.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": now_iso(), "h": round(self.elapsed_h(), 4), "what": what, "detail": detail}) + "\n")

    def elapsed_h(self) -> float:
        """Hours since the run started."""
        return (time.time() - self.t0) / 3600

    # -- one judged request --
    def call(self, who: str, method: str, path: str, body=None, expect=(200,)):
        """A signed-in request, timed, counted and judged: (ok, status, parsed JSON or None, body bytes). A 401 is a
        failure (a session that ended on its own), after which the person is signed in again."""
        status, raw, seconds, error = self.client.raw(method, path, body, self.client.tokens.get(who, ""))
        self.window["requests"] += 1
        self.totals["requests"] += 1
        self.window["lat_ms"].append(round(seconds * 1000))
        ok = status in expect
        now = time.time()
        if ok:
            self.last_success = now
            if self.failing_since is not None:
                self.worst_failing_s = max(self.worst_failing_s, now - self.failing_since)
                self.failing_since = None
        else:
            if self.failing_since is None:
                self.failing_since = now
            self._failure(f"{method} {path}", error or f"{status}: {raw[:200].decode('utf-8', 'replace')}")
            if status == 401:
                self.totals["relogins"] += 1
                self.log(f"{who} was signed out (401 on {path}); signing in again")
                self.client.login(who)
        parsed = None
        if ok and raw[:1] in (b"{", b"["):
            try:
                parsed = json.loads(raw)
            except ValueError:
                parsed = None
        return ok, status, parsed, raw

    def _mismatch(self, text: str) -> None:
        """A save whose read-back didn't match what the server said it did."""
        self.window["save_mismatches"] += 1
        self.totals["save_mismatches"] += 1
        self.log("SAVE MISMATCH: " + text)
        with open(self.out / "failures.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": now_iso(), "h": round(self.elapsed_h(), 4), "what": "save mismatch",
                                "detail": text}) + "\n")

    def _act(self, who: str, kind: str, params: dict):
        """Proposes and approves one action; the executed proposal's id, or None (the failure is already counted)."""
        ok, _, proposal, _ = self.call(who, "POST", "/api/actions/propose", {"kind": kind, "params": params})
        if not ok or not proposal:
            return None
        pid = proposal["proposal_id"]
        ok, _, done, _ = self.call(who, "POST", f"/api/actions/{pid}/approve")
        if not ok or not done:
            return None
        if done.get("status") != "executed":
            self._mismatch(f"{kind} approved but its status is {done.get('status')!r}: {done.get('error')!r}")
            return None
        return pid

    def save_cycle(self) -> None:
        """One save cycle: add a test record, see it on the Money screen, remove it (undo, or a delete action every
        other expense), see it gone. Alternates the two people and the two kinds of record."""
        self.save_n += 1
        n = self.save_n
        who = self.people[n % 2]
        marker = f"qa-endurance-{n:06d}"
        if n % 2:
            kind, params = "expense.add", {"amount": "12.34", "date": dt.date.today().isoformat(),
                                           "category": "Groceries", "description": marker, "payee": "Test Shop"}
        else:
            kind, params = "savings_goal.add", {"name": marker, "target_amount": "500"}
        pid = self._act(who, kind, params)
        if pid is None:
            return
        self.window["saves"] += 1
        self.totals["saves"] += 1
        ok, _, money, raw = self.call(who, "GET", "/api/money")
        if ok and marker.encode() not in raw:
            self._mismatch(f"{kind} {marker} executed but not on the Money screen")
        removed = False
        if kind == "expense.add" and n % 4 == 1 and money is not None:
            entry = find_id(money, marker)
            if entry:
                removed = self._act(who, "expense.delete", {"entry_id": entry}) is not None
        if not removed:
            ok, _, undone, _ = self.call(who, "POST", f"/api/actions/{pid}/undo")
            if ok and undone and undone.get("status") not in ("undone", "reverted"):
                self.log(f"undo of {kind} answered status {undone.get('status')!r}")
        ok, _, _, raw = self.call(who, "GET", "/api/money")
        if ok and marker.encode() in raw:
            self._mismatch(f"{kind} {marker} was removed but is still on the Money screen")

    # -- sampling --
    def _new_error_lines(self) -> int:
        """New ERROR/CRITICAL/Traceback lines since the last look, in server.log and MIA_HOME's logs."""
        found = 0
        files = [self.out / "server.log"] + sorted((self.home / "logs").rglob("*.log*"))
        for path in files:
            try:
                size = path.stat().st_size
                start = self.offsets.get(str(path), 0)
                if size < start:
                    start = 0  # rotated
                with open(path, "rb") as f:
                    f.seek(start)
                    chunk = f.read()
                self.offsets[str(path)] = start + len(chunk)
            except OSError:
                continue
            for line in chunk.decode("utf-8", "replace").splitlines():
                if ERROR_LINE.search(line):
                    found += 1
                    short = re.sub(r"^\S+ \S+\s+", "", line.strip())[:220]
                    if short not in self.error_examples and len(self.error_examples) < 40:
                        self.error_examples.append(short)
        return found

    def _data_size(self) -> tuple[int, float]:
        """Files and MiB under MIA_HOME (the throwaway data)."""
        n, size = 0, 0
        for root, _, files in os.walk(self.home):
            for name in files:
                try:
                    size += os.path.getsize(os.path.join(root, name))
                    n += 1
                except OSError:
                    pass
        return n, round(size / 2**20, 2)

    def sample(self) -> dict:
        """Writes one sample line (samples.jsonl) and progress.json; starts a new window."""
        import psutil

        s = {"t": now_iso(), "h": round(self.elapsed_h(), 4), "pid": self.server_pid}
        try:
            p = psutil.Process(self.server_pid)
            mem = p.memory_info()
            s.update(alive=p.is_running(), private_mib=round(getattr(mem, "private", mem.vms) / 2**20, 2),
                     rss_mib=round(mem.rss / 2**20, 2), handles=p.num_handles() if hasattr(p, "num_handles") else
                     p.num_fds(), threads=p.num_threads(), cpu_s=round(sum(p.cpu_times()[:2]), 1))
        except psutil.Error as e:
            s.update(alive=False, error=str(e))
        lat = sorted(self.window["lat_ms"])
        s.update({k: self.window[k] for k in ("requests", "failures", "saves", "save_mismatches")})
        if lat:
            s.update(p50_ms=lat[len(lat) // 2], p95_ms=lat[min(len(lat) - 1, int(len(lat) * 0.95))], max_ms=lat[-1])
        s["error_lines"] = self._new_error_lines()
        self.totals["server_error_lines"] += s["error_lines"]
        s["data_files"], s["data_mib"] = self._data_size()
        s["lat_ms"] = self.window["lat_ms"]
        with open(self.out / "samples.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(s) + "\n")
        self.window = self._new_window()
        self.heartbeat("running", last_sample=s)
        self.log(f"sample h={s['h']:.2f} private={s.get('private_mib')}MiB ws={s.get('rss_mib')}MiB "
                 f"handles={s.get('handles')} threads={s.get('threads')} req={s['requests']} fail={s['failures']} "
                 f"saves={s['saves']} p95={s.get('p95_ms')}ms errlines={s['error_lines']} data={s['data_mib']}MiB")
        return s

    def heartbeat(self, state: str, **extra) -> None:
        """progress.json: the state, when this process last wrote, and the totals so far."""
        last = extra.pop("last_sample", None)
        if last is not None:
            last = {k: v for k, v in last.items() if k != "lat_ms"}
            self._last_sample = last
        write_json(self.out / "progress.json", {
            "state": state, "heartbeat": now_iso(), "runner_pid": os.getpid(), "server_pid": self.server_pid,
            "started": self.started_iso, "elapsed_h": round(self.elapsed_h(), 3), "planned_hours": self.hours,
            "mark_24h": self.mark(24), "mark_end": self.mark(self.hours), "totals": self.totals,
            "worst_all_failing_s": round(self.worst_failing_s, 1), "model_standin_hits": MODEL_HITS,
            "pauses": self.pauses, "last_sample": getattr(self, "_last_sample", None),
            "error_line_examples": self.error_examples[:15], **extra})

    def mark(self, hours: float) -> str:
        """The local time `hours` after the start."""
        return dt.datetime.fromtimestamp(self.t0 + hours * 3600).astimezone().isoformat(timespec="seconds")

    # -- the run --
    def start(self) -> None:
        """Makes the run folder and throwaway home, starts the model stand-in and the server, signs both people in."""
        self.out.mkdir(parents=True, exist_ok=True)
        if any(self.out.iterdir()):
            raise SystemExit(f"{self.out} is not empty; a run folder is used once.")
        self.home = self.out / "home"
        self.home.mkdir()
        self.t0 = time.time()
        self.started_iso = now_iso()
        self.server_pid = None
        model_url = start_model_standin()
        info = {"started": self.started_iso, "planned_hours": self.hours, "runner_pid": os.getpid(),
                "code": str(self.code), "code_commit": git(self.code, "rev-parse", "HEAD"),
                "code_dirty": bool(git(self.code, "status", "--porcelain", "--untracked-files=no")),
                "script": str(HERE), "script_commit": git(REPO, "rev-parse", "HEAD"),
                "script_dirty": bool(git(REPO, "status", "--porcelain", "--", "tools/qa_endurance.py",
                                         "docs/qa/endurance_limits.json")),
                "limits_sha256": sha256(LIMITS_FILE), "limits": self.limits, "python": sys.version.split()[0],
                "python_exe": sys.executable, "sample_seconds": self.sample_every, "read_every_s": READ_EVERY,
                "save_every_s": SAVE_EVERY, "reads": READS, "model_standin": model_url, "mia_home": str(self.home)}
        write_json(self.out / "run.json", info)
        self.log(f"run starting: code {info['code_commit'][:10]} (dirty={info['code_dirty']}), script "
                 f"{info['script_commit'][:10]} (dirty={info['script_dirty']}), limits {info['limits_sha256'][:12]}")
        env = dict(os.environ)
        env.update({"MIA_HOME": str(self.home), "QT_QPA_PLATFORM": "offscreen", "PYTHONPATH": str(self.code),
                    "PYTHONUNBUFFERED": "1", "CUDA_VISIBLE_DEVICES": "-1", "OLLAMA_HOST": model_url,
                    "NO_PROXY": "127.0.0.1,localhost", "no_proxy": "127.0.0.1,localhost"})
        for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy"):
            env.pop(k, None)
        ready = self.out / "ready.json"
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        self.server_log = open(self.out / "server.log", "ab")
        self.proc = subprocess.Popen([sys.executable, str(HERE), "serve", "--code", str(self.code), "--home",
                                      str(self.home), "--ready", str(ready), "--model-url", model_url],
                                     cwd=str(self.code), env=env, stdout=self.server_log, stderr=subprocess.STDOUT,
                                     creationflags=flags)
        self.server_pid = self.proc.pid
        try:
            kill_with_me(self.proc.pid)
        except OSError as e:
            self.log(f"couldn't tie the server to this process ({e}); stop it by hand if this process is killed")
        for _ in range(600):
            if ready.exists() or self.proc.poll() is not None:
                break
            time.sleep(0.5)
        if not ready.exists():
            raise RuntimeError(f"the server didn't start (exit code {self.proc.poll()}); see server.log")
        r = json.loads(ready.read_text(encoding="utf-8"))
        if r["pid"] != self.proc.pid:  # a venv's python.exe on Windows is a launcher: the server is its child
            self.server_pid = r["pid"]
            try:
                kill_with_me(r["pid"])
            except OSError as e:
                self.log(f"couldn't tie the server ({r['pid']}) to this process ({e})")
        self.people = r["people"]
        self.client = Client(r["port"], self.limits["request_timeout_seconds"])
        self.client.passwords = list(zip(self.people, [p[2] for p in PEOPLE]))
        for who in self.people:
            if not self.client.login(who):
                raise RuntimeError(f"test person {who} couldn't sign in")
        self.log(f"server pid {self.server_pid} serving on 127.0.0.1:{r['port']}; model stand-in {model_url}; "
                 f"2 test people signed in; MIA_HOME {self.home}")
        keep_awake(True)

    def loop(self) -> tuple[str, str]:
        """Sends the load until the planned end or an early stop; (how it ended, why)."""
        end = self.t0 + self.hours * 3600
        next_read = next_save = time.time()
        next_sample = self.t0 + self.sample_every
        last_tick = time.time()
        i = 0
        hang = self.limits["hang_stop_minutes"] * 60
        self.heartbeat("running")
        while True:
            now = time.time()
            if now - last_tick > 120:  # this loop never sleeps that long: the PC slept or the process was frozen
                pause = {"from": dt.datetime.fromtimestamp(last_tick).astimezone().isoformat(timespec="seconds"),
                         "minutes": round((now - last_tick) / 60, 1)}
                self.pauses.append(pause)
                self.log(f"PAUSE: nothing ran for {pause['minutes']} min (PC asleep or the process frozen)")
            last_tick = now
            if now >= end:
                return "completed", f"reached the planned {self.hours} hours"
            if (self.out / "STOP").exists():
                return "stopped", "a STOP file was put in the run folder"
            if self.proc.poll() is not None:
                return "server_exited", f"the server process exited with code {self.proc.returncode}"
            if now - self.last_success > hang:
                return "server_hung", f"no request succeeded for {self.limits['hang_stop_minutes']} minutes"
            if now >= next_sample:
                self.sample()
                next_sample += self.sample_every
                for h in (24,):
                    if h < self.hours and self.elapsed_h() >= h and h not in self.summaries_done:
                        self.summaries_done.add(h)
                        write_summary(self.out, h)
                        self.log(f"wrote summary-{h}h")
                keep_awake(True)
            elif now >= next_save:
                self.save_cycle()
                next_save += SAVE_EVERY
            elif now >= next_read:
                who = self.people[(i // len(READS)) % 2]
                self.call(who, "GET", READS[i % len(READS)])
                i += 1
                next_read += READ_EVERY
            else:
                time.sleep(max(0.0, min(next_read, next_save, next_sample, end) - time.time()))
            # Fell far behind (a pause): skip the missed slots instead of bursting to catch up.
            now = time.time()
            if next_read < now - 10:
                next_read = now
            if next_save < now - 120:
                next_save = now

    def stop_server(self) -> None:
        """Ends the server process and the launcher that started it (a venv's python.exe on Windows)."""
        import psutil

        for pid in {self.server_pid, self.proc.pid if self.proc else None} - {None}:
            try:
                p = psutil.Process(pid)
                p.terminate()
                p.wait(timeout=30)
            except psutil.TimeoutExpired:
                p.kill()
            except psutil.Error:
                pass

    def finish(self, how: str, why: str) -> None:
        """Takes the last sample, records an early end, writes the end summary, stops the server."""
        try:
            self.sample()
        except Exception as e:  # noqa: BLE001
            self.log(f"last sample failed: {e}")
        if self.failing_since is not None:
            self.worst_failing_s = max(self.worst_failing_s, time.time() - self.failing_since)
        early = how != "completed"
        if early:
            write_json(self.out / "stopped.json", {"when": now_iso(), "elapsed_h": round(self.elapsed_h(), 3),
                                                   "how": how, "why": why, "restarted": False})
        self.heartbeat("finished" if not early else "stopped_early", ended=how, why=why,
                       worst_all_failing_s=round(self.worst_failing_s, 1))
        self.log(("RUN COMPLETED: " if not early else "RUN STOPPED EARLY: ") + why)
        self.stop_server()
        keep_awake(False)
        hours = self.hours if not early else None
        write_summary(self.out, hours)
        self.log(f"wrote {'summary-%gh' % self.hours if not early else 'summary-end'}")


def run(args) -> int:
    """Starts a run and sees it through to its end, recording an early end; never restarts anything."""
    r = Run(args)
    try:
        r.start()
    except BaseException as e:
        r.stop_server()
        if r.out.exists():
            write_json(r.out / "stopped.json", {"when": now_iso(), "how": "failed_to_start",
                                                "why": f"{type(e).__name__}: {e}", "restarted": False})
        raise
    try:
        how, why = r.loop()
    except KeyboardInterrupt:
        how, why = "interrupted", "this process was interrupted (Ctrl+C or a console close)"
    except Exception as e:  # noqa: BLE001 - the runner's own fault ends the run, recorded
        how, why = "runner_error", f"{type(e).__name__}: {e}\n{traceback.format_exc()[-1500:]}"
    r.finish(how, why)
    return 0


# ---- judging -----------------------------------------------------------------------------------------------------

def _median(values):
    """The median, or None for no values."""
    return statistics.median(values) if values else None


def _pct(values, q):
    """The q-th fraction percentile of values (nearest rank), or None."""
    if not values:
        return None
    values = sorted(values)
    return values[min(len(values) - 1, int(len(values) * q))]


def _slope(points):
    """Least-squares slope of (x, y) points, or None for fewer than three."""
    if len(points) < 3:
        return None
    mx = sum(x for x, _ in points) / len(points)
    my = sum(y for _, y in points) / len(points)
    den = sum((x - mx) ** 2 for x, _ in points)
    return sum((x - mx) * (y - my) for x, y in points) / den if den else None


def _in(samples, lo_h, hi_h):
    """Samples taken from lo_h (inclusive) to hi_h hours (inclusive at the end, so the last sample counts)."""
    return [s for s in samples if lo_h <= s["h"] <= hi_h and s.get("alive", True) and "private_mib" in s]


def coverage(samples, hours, limits) -> tuple[bool, str]:
    """Whether samples cover 0..hours with no gap longer than the limit; (ok, what was seen)."""
    hs = [0.0] + [s["h"] for s in samples if s["h"] <= hours + 0.01]
    gaps = [b - a for a, b in zip(hs, hs[1:])]
    worst = max(gaps) * 60 if gaps else None
    reached = hs[-1]
    ok = reached >= hours - limits["sample_minutes"] / 60 * 1.5 and worst is not None and \
        worst <= limits["max_sample_gap_minutes"]
    return ok, f"samples reach {reached:.2f} h of {hours}; longest gap between samples {worst:.1f} min" if worst \
        else "no samples"


def memory_check(samples, end_lo, end_hi, lim, limits, slope_limit=None) -> dict:
    """Private memory, handles and threads at the end window against the baseline window."""
    b_lo, b_hi = (m / 60 for m in limits["baseline_window_minutes"])
    base = [s for s in _in(samples, b_lo, b_hi) if s["h"] < b_hi]
    end = _in(samples, end_lo, end_hi)
    if not base or not end:
        return {"status": "incomplete", "seen": "not enough samples for the baseline or the end window"}
    b_mem, e_mem = _median([s["private_mib"] for s in base]), _median([s["private_mib"] for s in end])
    allowed = max(lim["memory_growth_mib_floor"], lim["memory_growth_fraction"] * b_mem)
    b_h, e_h = _median([s["handles"] for s in base]), max(s["handles"] for s in end)
    b_t, e_t = max(s["threads"] for s in base), max(s["threads"] for s in end)
    checks = {
        "memory_growth": (e_mem - b_mem <= allowed,
                          f"private memory {b_mem:.1f} MiB (median, baseline) -> {e_mem:.1f} MiB (median, end window): "
                          f"{e_mem - b_mem:+.1f} MiB, limit +{allowed:.1f}"),
        "handles": (e_h - b_h <= lim["handle_growth"],
                    f"handles {b_h:.0f} (baseline median) -> {e_h} (end-window max): {e_h - b_h:+.0f}, "
                    f"limit +{lim['handle_growth']}"),
        "threads": (e_t - b_t <= lim["thread_growth"],
                    f"threads {b_t} (baseline max) -> {e_t} (end-window max): {e_t - b_t:+d}, "
                    f"limit +{lim['thread_growth']}"),
    }
    if slope_limit is not None:
        pts = [(s["h"], s["private_mib"]) for s in _in(samples, limits["warmup_minutes"] / 60, end_hi)]
        sl = _slope(pts)
        checks["memory_trend"] = (sl is not None and sl <= slope_limit,
                                  f"private memory trend after warm-up {sl:+.3f} MiB/hour over {len(pts)} samples, "
                                  f"limit {slope_limit}" if sl is not None else "too few samples for a trend")
    return {"status": "passed" if all(ok for ok, _ in checks.values()) else "failed",
            "checks": {k: {"ok": ok, "seen": seen} for k, (ok, seen) in checks.items()}}


def judge(out: Path, upto_h) -> dict:
    """Both tests judged from what the run folder holds, up to upto_h hours (None: everything captured)."""
    out = Path(out)
    info = json.loads((out / "run.json").read_text(encoding="utf-8"))
    limits = info["limits"]
    samples = [json.loads(l) for l in (out / "samples.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()] \
        if (out / "samples.jsonl").exists() else []
    progress = json.loads((out / "progress.json").read_text(encoding="utf-8")) if (out / "progress.json").exists() else {}
    stopped = json.loads((out / "stopped.json").read_text(encoding="utf-8")) if (out / "stopped.json").exists() else None
    reached = samples[-1]["h"] if samples else 0.0
    upto = reached if upto_h is None else upto_h
    within = [s for s in samples if s["h"] <= upto + 0.01]
    pids = sorted({s["pid"] for s in samples})
    result = {"run_folder": str(out), "judged_at": now_iso(), "judged_up_to_h": round(upto, 3),
              "started": info["started"], "code_commit": info["code_commit"], "script_commit": info["script_commit"],
              "limits_sha256": info["limits_sha256"],
              "limits_file_unchanged": sha256(LIMITS_FILE) == info["limits_sha256"] if LIMITS_FILE.exists() else None,
              "stopped_early": stopped, "pauses": progress.get("pauses", []),
              "model_standin_hits": progress.get("model_standin_hits", {}),
              "server_error_lines": sum(s.get("error_lines", 0) for s in within),
              "error_line_examples": progress.get("error_line_examples", [])}

    # C14-T03: the first 24 hours.
    t3 = limits["C14-T03"]
    cov_ok, cov_seen = coverage(samples, t3["hours"], limits)
    if not cov_ok or any(p["minutes"] > limits["max_sample_gap_minutes"] for p in progress.get("pauses", [])
                         if _pause_h(p, info) <= t3["hours"]):
        result["C14-T03"] = {"status": "incomplete", "seen": cov_seen + (
            "; the PC slept or the process froze within the first 24 hours" if cov_ok else "")}
    else:
        mem = memory_check(samples, *t3["end_window_hours"], t3, limits, slope_limit=t3["memory_slope_mib_per_hour"])
        mem["coverage"] = cov_seen
        result["C14-T03"] = mem

    # C14-T04: 72 hours.
    t4 = limits["C14-T04"]
    reqs = sum(s["requests"] for s in within)
    fails = sum(s["failures"] for s in within)
    mism = sum(s["save_mismatches"] for s in within)
    saves = sum(s["saves"] for s in within)
    worst = progress.get("worst_all_failing_s", 0) or 0
    died = stopped is not None and stopped.get("how") in ("server_exited", "server_hung")
    checks = {
        "one_server_process": (len(pids) == 1 and not died and all(s.get("alive", True) for s in within),
                               f"server pids seen {pids}; " + (f"ended early: {stopped['why']}" if stopped else
                                                               "no early end")),
        "failed_requests": (reqs > 0 and fails / reqs <= t4["max_failed_request_fraction"],
                            f"{fails} of {reqs} requests failed ({(fails / reqs * 100) if reqs else 0:.3f}%), limit "
                            f"{t4['max_failed_request_fraction'] * 100:.1f}%"),
        "all_failing_stretch": (worst <= t4["max_all_failing_minutes"] * 60,
                                f"longest stretch with every request failing {worst / 60:.1f} min, limit "
                                f"{t4['max_all_failing_minutes']} min"),
        "saves_read_back": (mism <= t4["save_mismatches_allowed"],
                            f"{saves} save cycles, {mism} read-backs didn't match, limit {t4['save_mismatches_allowed']}"),
    }
    lat = lambda lo, hi: [v for s in within if lo <= s["h"] <= hi for v in s.get("lat_ms", [])]  # noqa: E731
    b95, e95 = _pct(lat(*t4["p95_baseline_hours"]), 0.95), _pct(lat(*t4["p95_end_hours"]), 0.95)
    cov4_ok, cov4_seen = coverage(within, t4["hours"], limits)  # only what was captured by upto_h
    if died:
        result["C14-T04"] = {"status": "failed", "checks": {k: {"ok": ok, "seen": s} for k, (ok, s) in checks.items()}}
    elif not cov4_ok or stopped is not None or any(p["minutes"] > limits["max_sample_gap_minutes"]
                                                    for p in progress.get("pauses", [])):
        status = "failed" if not all(ok for ok, _ in checks.values()) else "incomplete"
        result["C14-T04"] = {"status": status, "seen": cov4_seen + (f"; ended early: {stopped['why']}" if stopped
                                                                    else ""),
                             "checks_so_far": {k: {"ok": ok, "seen": s} for k, (ok, s) in checks.items()}}
    else:
        allowed95 = max(b95 * t4["p95_ratio"], b95 + t4["p95_floor_ms"]) if b95 is not None else None
        checks["no_slowdown"] = (b95 is not None and e95 is not None and e95 <= allowed95,
                                 f"95th percentile response {b95} ms (hours {t4['p95_baseline_hours']}) -> {e95} ms "
                                 f"(hours {t4['p95_end_hours']}), limit {allowed95} ms")
        mem = memory_check(within, *t4["end_window_hours"], t4, limits)
        for k, v in mem.get("checks", {}).items():
            checks["end_" + k] = (v["ok"], v["seen"])
        if mem["status"] == "incomplete":
            checks["end_memory"] = (False, mem["seen"])
        result["C14-T04"] = {"status": "passed" if all(ok for ok, _ in checks.values()) else "failed",
                             "coverage": cov4_seen,
                             "checks": {k: {"ok": ok, "seen": s} for k, (ok, s) in checks.items()}}
    result["totals_in_window"] = {"requests": reqs, "failures": fails, "saves": saves, "save_mismatches": mism,
                                  "p50_ms": _pct(lat(0, upto), 0.5), "p95_ms": _pct(lat(0, upto), 0.95),
                                  "max_ms": max(lat(0, upto), default=None)}
    return result


def _pause_h(pause, info) -> float:
    """When a pause began, in hours after the start."""
    try:
        return (dt.datetime.fromisoformat(pause["from"]) - dt.datetime.fromisoformat(info["started"])).total_seconds() \
            / 3600
    except (KeyError, ValueError):
        return 0.0


def write_summary(out: Path, hours) -> dict:
    """Writes summary-<hours>h.json/.md (summary-end.* when hours is None) and returns the judgement."""
    result = judge(out, hours)
    name = f"summary-{hours:g}h" if hours is not None else "summary-end"
    write_json(Path(out) / f"{name}.json", result)
    lines = [f"# MIA endurance run: {name}", "",
             f"- Started {result['started']}; judged up to {result['judged_up_to_h']} h at {result['judged_at']}",
             f"- Code {result['code_commit']}; script {result['script_commit']}; limits sha256 "
             f"{result['limits_sha256'][:16]} (unchanged since the start: {result['limits_file_unchanged']})"]
    if result["stopped_early"]:
        lines.append(f"- **Stopped early** at {result['stopped_early']['when']}: {result['stopped_early']['why']}")
    if result["pauses"]:
        lines.append(f"- Pauses (PC asleep or the process frozen): {result['pauses']}")
    lines.append(f"- Model stand-in calls (the live model was never used): {result['model_standin_hits'] or 'none'}")
    lines.append(f"- Totals: {result['totals_in_window']}")
    lines.append(f"- Error lines in the server's logs: {result['server_error_lines']}")
    for test in ("C14-T03", "C14-T04"):
        t = result[test]
        lines += ["", f"## {test}: {t['status']}"]
        if "seen" in t:
            lines.append(f"- {t['seen']}")
        for k, v in (t.get("checks") or t.get("checks_so_far") or {}).items():
            lines.append(f"- {'ok' if v['ok'] else 'NOT OK'} {k}: {v['seen']}")
    if result["error_line_examples"]:
        lines += ["", "## Error lines seen (first of each)"] + [f"- `{e}`" for e in result["error_line_examples"]]
    (Path(out) / f"{name}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return result


def status(args) -> int:
    """Prints a run's state, and says so when its heartbeat went stale (the runner was killed or the PC restarted)."""
    out = Path(args.out)
    p = json.loads((out / "progress.json").read_text(encoding="utf-8"))
    age = (dt.datetime.now().astimezone() - dt.datetime.fromisoformat(p["heartbeat"])).total_seconds() / 60
    print(json.dumps({k: p.get(k) for k in ("state", "started", "elapsed_h", "mark_24h", "mark_end", "heartbeat",
                                            "totals", "last_sample", "pauses")}, indent=1))
    if p["state"] == "running" and age > 15:
        print(f"\nThe heartbeat is {age:.0f} minutes old: the runner isn't alive (killed, or the PC restarted). "
              "It recorded no reason; `summarize` judges what was captured.")
    return 0


def main(argv=None) -> int:
    """Command line: run, serve (internal), status, summarize."""
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[1])
    sub = parser.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="start a run and see it through")
    r.add_argument("--code", required=True, help="the MIA checkout under test")
    r.add_argument("--out", required=True, help="an empty folder for this run")
    r.add_argument("--hours", type=float, default=72.0)
    r.add_argument("--sample-minutes", type=float, default=None, help="override the limits' 5 (trials only)")
    s = sub.add_parser("serve", help="internal: the server child process")
    s.add_argument("--code", required=True)
    s.add_argument("--home", required=True)
    s.add_argument("--ready", required=True)
    s.add_argument("--model-url", required=True)
    for name in ("status", "summarize"):
        x = sub.add_parser(name)
        x.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    if args.cmd == "serve":
        return serve(args)
    if args.cmd == "status":
        return status(args)
    if args.cmd == "summarize":
        print(json.dumps(write_summary(Path(args.out), None), indent=1))
        return 0
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
