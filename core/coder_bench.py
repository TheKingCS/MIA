"""
core.coder_bench
==================

The commands MIA's own coder may run while she works (DEC-0320; Zac,
2026-12-30: "MIA needs to be able to run commands but in a safe way that
doesn't break her if she does something wrong").

**A short list, never a shell** (`COMMANDS`): run one test file, check the
documentation rules, read a file, search the code. She names a command and
gives it one argument; code checks the argument, builds the call itself and
gives her back what it said. Nothing she writes is ever a command line.

**What keeps a mistake from reaching her** (`run()`):

- Everything happens in the lab: a copy of her code in a folder of its own
  (core/dev_lab.py), with no records, settings or credentials in it. The
  running MIA is never the working folder.
- A path must stay inside that copy, links followed.
- A command leaves no trace: any file it changed, made or deleted is put
  back (`_put_back`), so only her edits to her listed files are ever kept,
  and a test can't be rewritten by the code it tests.
- A time limit, after which the command and everything it started is ended.
- Its environment carries no keys or tokens, and its home folder is an
  empty temporary one.

**Read before it runs** (`hazards()`): a test runs the code she just wrote,
so each edit is read first. One that adds a way to delete files, start
programs, reach the network or the Windows registry, run text as code, or
name a place outside MIA isn't kept, and she's told why
(core/mia_coder.py).

What this isn't: a sandbox. Code run by a test runs as the person signed in
to the PC, so these rules stop mistakes, not a determined attacker. On the
lab's protected list: she can't widen her own commands.
"""

from __future__ import annotations

import ast
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

COMMANDS = {
    "run_tests": "run one test file; arg: its path, e.g. tests/test_region.py",
    "check_docs": "check the documentation rules (every file, class and function described); arg: \"\"",
    "read_file": "read a file you weren't given; arg: its path, or path:line to start at a line",
    "search": "find an exact piece of text in the code; arg: the text",
}
TIMEOUT = 240  # seconds for one command
SAID = 5_000  # characters of its output she's given
READ_LINES = 200
_TEST = re.compile(r"^tests/[A-Za-z0-9_/]+\.py$")
_SECRET = re.compile(r"KEY|TOKEN|SECRET|PASSW|CREDENTIAL|AUTH", re.I)
_MODULES = {"subprocess", "ctypes", "socket", "winreg", "multiprocessing", "requests", "httpx", "urllib.request",
            "http.client", "smtplib", "ftplib"}
_CALLS = {"eval", "exec", "__import__", "os.system", "os.popen", "os.remove", "os.unlink", "os.rmdir",
          "os.removedirs", "os.kill", "os.startfile", "shutil.rmtree", "shutil.move", "Path.home"}
_METHODS = {"unlink", "rmdir", "rmtree", "expanduser"}
_OUTSIDE = re.compile(r"^(?:[A-Za-z]:[\\/]|\\\\\w|~[\\/]|/(?:home|etc|usr|var|root|Users)/)")


def hazards(text: str) -> Counter:
    """Pure logic. What a Python file does that a lesson shouldn't: each risky import, call or outside path, counted,
    so an edit is judged on what it adds. Empty for one that doesn't parse (it can't run either)."""
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return Counter()
    found: Counter = Counter()
    for node in ast.walk(tree):
        names: list[str] = []
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [f"{node.module or ''}.{a.name}" for a in node.names]
        for name in names:
            risky = next((m for m in _MODULES if name == m or name.startswith(m + ".")), "")
            if risky or name in _CALLS:
                found[f"imports {risky or name}"] += 1
        if isinstance(node, ast.Call):
            called = ast.unparse(node.func)
            if called in _CALLS or (isinstance(node.func, ast.Attribute) and node.func.attr in _METHODS):
                found[f"calls {called}()"] += 1
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and _OUTSIDE.match(node.value):
            found[f"names a place outside MIA ({node.value[:40]})"] += 1
    return found


def added_hazards(before: str, after: str) -> list[str]:
    """Pure logic. The risky things an edit adds to a Python file, in words; what was already there doesn't count."""
    return sorted(hazards(after) - hazards(before))


def _inside(cwd: Path, name: str) -> Path:
    """A path she named, checked to be inside the lab copy and not git's own folder; ValueError otherwise."""
    root = Path(cwd).resolve()
    path = (root / str(name).strip().replace("\\", "/")).resolve()
    if root not in path.parents or ".git" in path.relative_to(root).parts:
        raise ValueError(f"{name} is outside your copy.")
    return path


def _environment(home: str) -> dict:
    """The environment a command gets: this one without anything named like a secret, its home and temporary folders
    an empty one, and Qt kept off the screen."""
    kept = {k: v for k, v in os.environ.items() if not _SECRET.search(k)}
    return {**kept, "HOME": home, "USERPROFILE": home, "TEMP": home, "TMP": home, "QT_QPA_PLATFORM": "offscreen",
            "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"}


def _end(process: subprocess.Popen) -> None:
    """Ends a command that ran too long, with everything it started."""
    if sys.platform == "win32":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)], capture_output=True,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    else:
        import signal

        try:
            os.killpg(process.pid, signal.SIGKILL)
        except OSError:
            pass
    process.kill()


def _call(args: list[str], cwd: Path, timeout: int) -> str:
    """Runs one program (a list, never a shell) in the lab copy and returns what it said, or that it was stopped."""
    with tempfile.TemporaryDirectory(prefix="mia-bench-", ignore_cleanup_errors=True) as home:
        process = subprocess.Popen(args, cwd=str(cwd), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
                                   env=_environment(home), start_new_session=sys.platform != "win32",
                                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        try:
            return process.communicate(timeout=timeout)[0] or ""
        except subprocess.TimeoutExpired:
            _end(process)
            process.communicate()
            return f"Stopped: it ran longer than {timeout} seconds. Look for a loop that never ends."


def _changed(cwd: Path) -> dict:
    """Each file git sees as changed or new in the copy, with its contents (None when it's been deleted)."""
    from core.dev_lab import _git

    out = {}
    listed = (_git("diff", "--name-only", "-z", "HEAD", cwd=cwd) + "\0"
              + _git("ls-files", "--others", "--exclude-standard", "-z", cwd=cwd))
    for name in filter(None, listed.split("\0")):
        path = Path(cwd) / name
        out[name] = path.read_bytes() if path.is_file() else None
    return out


def _put_back(cwd: Path, before: dict) -> list[str]:
    """Undoes whatever a command changed in the copy, from how it was `before`; returns the files it put back."""
    from core.dev_lab import _git

    after, undone = _changed(cwd), []
    for name in sorted(set(before) | set(after)):
        if name in before and name in after and before[name] == after[name]:
            continue
        path = Path(cwd) / name
        if name not in before and _git("ls-files", "--", name, cwd=cwd):
            _git("checkout", "HEAD", "--", name, cwd=cwd)  # it was as committed
        elif before.get(name) is None:
            path.unlink(missing_ok=True)  # it wasn't there
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(before[name])
        undone.append(name)
    return undone


def _short(text: str) -> str:
    """The end of a long output (where pytest says what failed), within what she can be given."""
    text = text.strip()
    return text if len(text) <= SAID else "...\n" + text[-SAID:]


def _read(cwd: Path, arg: str) -> str:
    """A file in the copy, or READ_LINES of it from a line."""
    found = re.match(r"^(.*?)(?::(\d+))?$", arg, re.S)  # path, or path:line (a drive letter's colon isn't one)
    name, line = found.group(1), found.group(2)
    path = _inside(cwd, name)
    if not path.is_file():
        return f"There's no file {name}."
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    start = max(1, int(line or 1))
    shown = "\n".join(lines[start - 1:start - 1 + READ_LINES])[:SAID * 2]
    return f"{name}, {len(lines)} lines, from line {start}:\n{shown}"


def _search(cwd: Path, text: str) -> str:
    """Where an exact piece of text is in the copy, the first 40 places."""
    from core.dev_lab import _git

    if not text:
        return "Search for what? Give the text."
    hits = [ln[:220] for ln in _git("grep", "-n", "-I", "-F", "--untracked", "-e", text, cwd=cwd,
                                    check=False).splitlines()]
    more = f"\n...and {len(hits) - 40} more" if len(hits) > 40 else ""
    return "\n".join(hits[:40]) + more if hits else "Not found."


def run(command: str, arg: str, cwd: Path, python: str, timeout: int = TIMEOUT) -> str:
    """One of her commands in the lab copy: what it said, or why it wasn't run. Never raises for something she got
    wrong, and never leaves a change behind."""
    from core.dev_lab import ATLAS, refresh_atlas

    cwd, arg = Path(cwd), str(arg or "").strip()
    try:
        if command == "read_file":
            return _read(cwd, arg)
        if command == "search":
            return _search(cwd, arg)
        if command not in COMMANDS:
            return f"There's no command {command}. You have: {', '.join(COMMANDS)}."
        name = "tests/test_documentation.py" if command == "check_docs" else arg.replace("\\", "/")
        if not _TEST.match(name) or not _inside(cwd, name).is_file():
            return f"{name or 'Nothing'} isn't a test file here. Give one path, like tests/test_region.py."
        before = _changed(cwd)
        try:
            if command == "check_docs":
                refresh_atlas(cwd)  # the lab does this for her at the end, so it's never what fails here
            said = _call([python, "-m", "pytest", "-q", "-p", "no:cacheprovider", name], cwd, timeout)
        finally:
            undone = [f for f in _put_back(cwd, before) if f != ATLAS]
        return _short(said) + (f"\n(It changed {', '.join(undone[:5])}; that was put back.)" if undone else "")
    except (OSError, ValueError, RuntimeError) as problem:
        return f"That didn't run: {str(problem)[:300]}"
