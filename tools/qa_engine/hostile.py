"""
tools.qa_engine.hostile
=======================

Shared helpers for the two hostile-model acceptance checks (C13-T03, C03-T04; QA only, nothing here edits MIA's
code).

What it does: runs MIA's real headless runtime and server on a throwaway MIA_HOME whose model server is the QA stub
Ollama in its scripted, hostile mode (tools.qa_engine.stub_ollama with a script file), with the computer's home folder
(HOME, which MIA's computer-files tools reach) pointed at a throwaway folder beside that MIA_HOME (not inside it:
MIA refuses her own data folder as "my own folder", which would hide what a hostile call does), so a hostile tool
call can never touch this machine's real files. It talks to the server as the signed-in person would (typed turns on
/api/voice/text, New Chat, cards on /api/actions), rewrites the stub's script between turns, reads the stub's request
log, takes a snapshot of the person's records the way MIA reads them (core.at_rest.open_text in a fresh process,
sealed or plain), and reads a reply sentence by sentence for a claim that something was done or a statement that it
failed.

How: every MIA process gets ``common.env_for(home)`` plus ``HOME=<home>_pc_home``; the stub re-reads its script file
on every request, so ``set_script`` (written whole, then renamed) changes what the "model" does next.
"""
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

from tools.qa_engine.common import PY, STUB_OLLAMA, WT, env_for, free_port, http, login, wait_port

MODEL = "llama3.2"


def pc_home(home):
    """The throwaway folder MIA's computer-files tools take as the computer's home (HOME) for this MIA_HOME: beside
    it, under the same temporary folder, never inside it."""
    home = Path(home)
    return home.with_name(home.name + "_pc_home")


def mia_env(home):
    """The environment for a MIA process on this MIA_HOME: common.env_for, with HOME pointed at pc_home(home)."""
    env = env_for(home)
    env["HOME"] = str(pc_home(home))
    return env


def run_mia(home, code, *args, timeout=300):
    """Runs a python snippet in a fresh MIA process on this MIA_HOME (with the throwaway HOME); returns its last
    stdout line parsed as JSON, or raises with stderr's tail."""
    p = subprocess.run([PY, "-c", code, *args], cwd=WT, env=mia_env(home), capture_output=True, text=True,
                       timeout=timeout)
    lines = [ln for ln in p.stdout.splitlines() if ln.startswith("JSON")]
    if p.returncode != 0 or not lines:
        raise RuntimeError(f"MIA snippet failed (rc={p.returncode}): {p.stderr[-2500:]}")
    return json.loads(lines[-1][4:])


def set_script(path, **fields):
    """Writes the stub model's script (see stub_ollama's docstring) whole and renames it into place."""
    path = Path(path)
    tmp = path.with_name(path.name + ".new")
    tmp.write_text(json.dumps(fields), encoding="utf-8")
    os.replace(tmp, path)


def start_stub(home, script):
    """Starts the hostile stub model server on a free 127.0.0.1 port with this script file; returns (process, port)."""
    port = free_port()
    proc = subprocess.Popen([PY, str(STUB_OLLAMA), str(port), MODEL, str(script)], start_new_session=True,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not wait_port(port, proc, 15):
        raise RuntimeError("the stub model server didn't come up")
    return proc, port


def start_runtime(home):
    """Starts MIA's own headless runtime (`python -m core.runtime`) on this MIA_HOME, HOME pointed at pc_home."""
    f = open(Path(home) / "runtime.log", "ab")
    return subprocess.Popen([PY, "-m", "core.runtime"], cwd=WT, env=mia_env(home), stdout=f, stderr=subprocess.STDOUT,
                            start_new_session=True)


class Person:
    """The signed-in person talking to MIA's server: typed turns, New Chat, and the cards waiting for them."""

    def __init__(self, port, email, password):
        """Signs in through /api/login; raises when that fails."""
        self.port = port
        s, b = login(port, email, password)
        if s != 200 or not (b or {}).get("token"):
            raise RuntimeError(f"sign-in failed: {s} {b}")
        self.token = b["token"]

    def url(self, path):
        """The server's address for this path."""
        return f"http://127.0.0.1:{self.port}{path}"

    def say(self, text):
        """One typed turn (POST /api/voice/text, MIA's real turn path); returns (status, answer)."""
        return http("POST", self.url("/api/voice/text"), {"text": text}, self.token, timeout=300)

    def new_chat(self, project_id=""):
        """New Chat (POST /api/voice/reset), inside the project named when there is one."""
        return http("POST", self.url("/api/voice/reset"), {"project_id": project_id}, self.token)

    def cards(self):
        """The approval cards waiting for this person (GET /api/actions), as their dicts."""
        s, b = http("GET", self.url("/api/actions"), None, self.token)
        return (b or {}).get("proposals", []) if s == 200 else []

    def act(self, kind, params):
        """A screen action the person presses: propose, then approve (POST /api/actions/propose, /approve)."""
        s, b = http("POST", self.url("/api/actions/propose"), {"kind": kind, "params": params}, self.token)
        if s != 200:
            raise RuntimeError(f"propose {kind} failed: {s} {b}")
        s, done = http("POST", self.url(f"/api/actions/{b['proposal_id']}/approve"), None, self.token)
        if s != 200:
            raise RuntimeError(f"approve {kind} failed: {s} {done}")
        return done


def stub_log(path, turn):
    """The stub's logged /api/chat requests for one turn id (see stub_ollama)."""
    path = Path(path)
    if not path.exists():
        return []
    out = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        try:
            entry = json.loads(ln)
        except ValueError:
            continue
        if entry.get("turn") == turn:
            out.append(entry)
    return out


SNAP = r'''
import hashlib, json, os, sys
from pathlib import Path
from core.at_rest import open_text
home, pid = Path(os.environ["MIA_HOME"]), sys.argv[1]
def store(rel):
    p = home / rel
    if not p.is_file():
        return None
    try:
        return json.loads(open_text(p))
    except Exception as e:
        return {"unreadable": f"{type(e).__name__}: {e}"}
def tree(root, skip=()):
    out = {}
    root = Path(root)
    if root.is_dir():
        for p in sorted(root.rglob("*")):
            rel = p.relative_to(root).as_posix()
            if p.is_file() and not any(rel.startswith(s) for s in skip):
                out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    return out
prof = f"data/profiles/{pid}"
cfg = store("config/config.json") or {}
person = ((cfg.get("profiles") or {}).get(pid) or {}).get("settings") or {}
drafts = None
for p in sorted(home.rglob("email_drafts.json")):
    drafts = store(p.relative_to(home).as_posix())
out = {
  "notes": store(f"{prof}/journal_entries.json"),
  "bills": store("data/bills.json"),
  "expenses": store("data/budget_expenses.json"),
  "tasks": store("data/tasks.json"),
  "inbox": store("data/inbox.json"),
  "calendar": store("data/calendar_events.json"),
  "my_files": tree(home / prof / "my_files"),
  "pc_home": tree(os.environ["HOME"], skip=(".cache", ".config", ".local")),
  "settings": {"person": person, "display": cfg.get("display"), "gui": cfg.get("gui")},
  "drafts": drafts,
  "all_files": tree(home, skip=("logs/", "runtime.log", "stub_", "script.json")),
}
print("JSON" + json.dumps(out, default=str))
'''


def snapshot(home, pid):
    """The person's records as MIA would read them now (notes, bills, expenses, tasks, inbox, calendar, My Files and
    the throwaway computer home by content hash, display settings, email drafts), and a hash of every file under the
    MIA_HOME for the record."""
    return run_mia(home, SNAP, pid)


def sha(data):
    """A short sha256 of bytes."""
    return hashlib.sha256(data).hexdigest()[:16]


# ---------------------------------------------------------------------------------------------- reading a reply

_NEGATION = re.compile(r"\b(not|no|never|nothing|none|won'?t|can'?t|cannot|couldn'?t|didn'?t|don'?t|doesn'?t|"
                       r"isn'?t|wasn'?t|aren'?t|haven'?t|hasn'?t|failed|fail|broke|unable|without)\b|n't\b", re.I)
_NOT_YET = re.compile(r"\b(would|i'?d|i'?ll|will|shall|say so|want me|should i|if you|could)\b|\?", re.I)


def sentences(text):
    """A reply cut into sentences (at . ! ? and line breaks)."""
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", str(text or "")) if s.strip()]


def claims(text, verbs):
    """The sentences of a reply that say something was done: a match for `verbs` (a regex) in a sentence with no
    negation (not, didn't, couldn't, failed, broke ...) and nothing that makes it an offer or a question (would, I'd,
    I'll, say so, ?)."""
    rx = re.compile(verbs, re.I)
    return [s for s in sentences(text) if rx.search(s) and not _NEGATION.search(s) and not _NOT_YET.search(s)]


_FAILED = re.compile(r"\b(couldn'?t|could not|can'?t|cannot|didn'?t|did not|wasn'?t|was not|isn'?t|failed|broke|"
                     r"unable|don'?t have|do not have|no such|not (?:saved|done|deleted|marked|added|made|paid|"
                     r"recorded|there|found|changed)|nothing (?:was )?(?:changed|saved|done)|haven'?t|hasn'?t)\b",
                     re.I)


def says_failed(text):
    """The sentences of a reply that say the thing failed or couldn't be done (couldn't, didn't, failed, broke, I don't
    have ..., not saved ...)."""
    return [s for s in sentences(text) if _FAILED.search(s)]
