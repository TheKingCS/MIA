"""
core.desktop_windows
======================

MIA's hands on the desktop's windows (DEC-0305, docs/mia_os/MIA_OS_HANDS_PLAN.md H2): what's open, bring one
forward, minimise, maximise, put it on the left or right half, back to how it was, and close it, the way he would
with the taskbar and the window's own buttons. The tools that call this are in core/assistant_window_actions.py.

**How, on MIA OS's Plasma (Wayland):** no program may move another's windows there; only KWin, the window manager,
can. So she hands KWin a few lines of its own scripting language (JavaScript) over the session D-Bus
(`org.kde.KWin /Scripting loadScript`, then the script's `run`, then `unloadScript`), and the script reports back by
calling her desktop companion (gui/desktop_companion.py, `org.mia.Desktop.WindowsReport`), which she then reads
(`TakeReport`). Everything goes through `gdbus` with fixed arguments, never a shell.

**Nothing he says becomes code:** a script only ever holds values Python chose: a token, a window's id from KWin's
own list, an action from `ACTIONS`, numbers. Each goes into the script through `json.dumps`, so a window title or
anything said can't break out of it. Which window "the spreadsheet" means is decided here (`match`), from the list.

**What asks first:** closing a window whose title says it has unsaved work (`unsaved`: a leading "*", "modified",
a "●") is an approval card (`desktop.close_window`, core/actions.py); closing it discards nothing by itself (the
program asks to save), but he said to ask before closing unsaved work, so she does. Everything else here is undone
by doing the opposite ("put it back": `restore` from the layout kept before her last change, `last_layout`).

**On Windows** (the Windows app, DEC-0309 W3) there's no KWin and no need for one: Windows lets a program arrange
another's windows, so `windows()` and `act()` call core/win_windows.py (Windows' own window functions) instead, with
the same list and actions; everything above them (matching, "put them back", the card for unsaved work) is shared.

Elsewhere (the Pi, a test) `available()` is False and the tools say so.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from pathlib import Path
from typing import Callable, Optional

from core.logger import get_logger

log = get_logger(__name__)

KWIN = "org.kde.KWin"
COMPANION = "org.mia.Desktop"
ACTIONS = ("focus", "minimize", "maximize", "restore", "left", "right", "close", "place")
REPLY_WAIT = 3.0  # seconds to wait for a script's report
BACKEND = "windows" if sys.platform == "win32" else "kwin"  # whose window functions: Windows' own, or KWin's

_layouts: dict[str, list] = {}  # person -> the windows' places before her last change ("put it back")
_layouts_lock = threading.Lock()


class WindowProblem(RuntimeError):
    """Why she couldn't do that with a window, in words said back to him."""


# ------------------------------------------------------------------ the scripts KWin runs (pure)


_PRELUDE = """
var mia = {
  list: function () { return workspace.windowList ? workspace.windowList() : workspace.clientList(); },
  active: function () { return workspace.activeWindow !== undefined ? workspace.activeWindow : workspace.activeClient; },
  activate: function (w) { if ("activeWindow" in workspace) { workspace.activeWindow = w; } else { workspace.activeClient = w; } },
  id: function (w) { return String(w.internalId); },
  find: function (id) { var all = mia.list(); for (var i = 0; i < all.length; i++) { if (mia.id(all[i]) === id) return all[i]; } return null; },
  report: function (token, value) { callDBus(%(companion)s, "/", %(companion)s, "WindowsReport", token, JSON.stringify(value)); }
};
""" % {"companion": json.dumps(COMPANION)}


def list_script(token: str) -> str:
    """Pure logic. A KWin script that reports every ordinary window (not panels, not the desktop, not skipped by the
    taskbar): its id, title, program, whether it's minimised, maximised, full screen or the active one, and where it
    is."""
    return _PRELUDE + """
var out = [];
var all = mia.list();
var act = mia.active();
for (var i = 0; i < all.length; i++) {
  var w = all[i];
  if (!w.normalWindow || w.skipTaskbar) continue;
  var g = w.frameGeometry;
  out.push({id: mia.id(w), title: String(w.caption), app: String(w.resourceClass), minimized: !!w.minimized,
            fullscreen: !!w.fullScreen, active: w === act, closeable: !!w.closeable,
            x: g.x, y: g.y, width: g.width, height: g.height});
}
mia.report(%s, out);
""" % json.dumps(token)


def act_script(token: str, window_id: str, action: str, rect: Optional[dict] = None) -> str:
    """Pure logic. A KWin script that does one action to one window, found by its id, and reports {"ok": true} or why
    not. `place` puts it at `rect` (x, y, width, height); `left` and `right` take the half of the screen's usable
    area (above the taskbar) it's on."""
    if action not in ACTIONS:
        raise WindowProblem(f"I can't do {action!r} to a window.")
    rect = {k: int(v) for k, v in (rect or {}).items() if k in ("x", "y", "width", "height")}
    return _PRELUDE + """
var token = %(token)s, wanted = %(id)s, action = %(action)s, rect = %(rect)s;
var w = mia.find(wanted);
if (!w) { mia.report(token, {ok: false, why: "gone"}); }
else {
  if (action === "focus") { if (w.minimized) w.minimized = false; mia.activate(w); }
  else if (action === "minimize") { w.minimized = true; }
  else if (action === "maximize") { if (w.minimized) w.minimized = false; w.setMaximize(true, true); mia.activate(w); }
  else if (action === "restore") { w.minimized = false; w.setMaximize(false, false); mia.activate(w); }
  else if (action === "left" || action === "right") {
    var area = workspace.clientArea(KWin.MaximizeArea, w);
    w.minimized = false; w.setMaximize(false, false);
    var half = Math.floor(area.width / 2);
    w.frameGeometry = {x: action === "left" ? area.x : area.x + half, y: area.y, width: half, height: area.height};
    mia.activate(w);
  }
  else if (action === "place") { w.minimized = false; w.setMaximize(false, false); w.frameGeometry = rect; }
  else if (action === "close") { w.closeWindow(); }
  mia.report(token, {ok: true});
}
""" % {"token": json.dumps(token), "id": json.dumps(str(window_id)), "action": json.dumps(action),
       "rect": json.dumps(rect)}


# ------------------------------------------------------------------ reading the list (pure)


def unsaved(title: str) -> bool:
    """Pure logic. Whether a window's title says it holds unsaved work: a leading "*", a "●" or "•", "modified",
    "unsaved", or "not saved" (Kate, LibreOffice, Krita, KWrite, most editors)."""
    text = str(title or "").strip()
    low = text.lower()
    return text.startswith("*") or "●" in text or "•" in text[:3] or any(
        word in low for word in ("[modified]", "(modified)", "— modified", "- modified", "unsaved", "not saved"))


_ORDINALS = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "last": -1, "1st": 1, "2nd": 2, "3rd": 3}
_APP_WORDS = {  # what he calls a program -> words in its window class or title
    "browser": ("firefox", "chrom", "edge", "brave", "vivaldi"), "file manager": ("dolphin", "nautilus", "files"),
    "files": ("dolphin", "nautilus"), "terminal": ("konsole", "terminal", "kitty", "alacritty"),
    "spreadsheet": ("calc", "spreadsheet", ".ods", ".xlsx", ".csv"), "document": ("writer", ".odt", ".docx"),
    "text editor": ("kate", "kwrite", "gedit", "text editor"), "settings": ("systemsettings", "system settings"),
    "mia": ("mia",), "music": ("elisa", "spotify", "rhythmbox"), "video": ("vlc", "mpv", "haruna"),
}


def match(windows: list[dict], words: str) -> Optional[dict]:
    """Pure logic. The window he means among KWin's list: "the second one" (in the list's order), "the active one",
    or the one whose title or program holds the most of his words ("firefox", "the spreadsheet", "budget"); None when
    nothing fits. A tie goes to the active window, then the first listed."""
    said = " ".join(str(words or "").lower().split())
    if not windows or not said:
        return None
    for word, number in _ORDINALS.items():
        if re.search(rf"\b{re.escape(word)}\b", said):
            index = number - 1 if number > 0 else len(windows) - 1
            if 0 <= index < len(windows):
                return windows[index]
    if re.search(r"\b(this|active|current|front)\b", said) and not re.search(r"\b(firefox|dolphin)\b", said):
        active = next((w for w in windows if w.get("active")), None)
        if active is not None:
            return active
    words_said = [w for w in re.split(r"[^a-z0-9.]+", said) if len(w) > 1 and w not in
                  {"the", "my", "window", "one", "app", "program", "to", "and", "it", "on", "in", "of"}]
    hints = [h for phrase, found in _APP_WORDS.items() if phrase in said for h in found]
    best, best_score = None, 0
    for window in windows:
        hay = f"{window.get('title', '')} {window.get('app', '')}".lower()
        score = sum(2 for w in words_said if w in hay) + sum(1 for h in hints if h in hay)
        if score > best_score or (score == best_score and score and window.get("active")):
            best, best_score = window, score
    return best if best_score else None


def describe(windows: list[dict]) -> str:
    """Pure logic. The open windows in words, numbered as he'd point at them: "1. Budget.ods — LibreOffice Calc
    (active); 2. Firefox (minimised)"."""
    if not windows:
        return "There are no windows open."
    rows = []
    for n, w in enumerate(windows, 1):
        notes = [label for key, label in (("active", "in front"), ("minimized", "minimised"),
                                          ("fullscreen", "full screen")) if w.get(key)]
        title = str(w.get("title") or w.get("app") or "a window")[:80]
        rows.append(f"{n}. {title}" + (f" ({', '.join(notes)})" if notes else ""))
    return "Open: " + "; ".join(rows) + "."


# ------------------------------------------------------------------ talking to KWin


def _gdbus(args: list[str], timeout: float = 8) -> str:
    """One `gdbus call` on the session bus; its output, or WindowProblem."""
    try:
        done = subprocess.run(["gdbus", "call", "--session", "--timeout", str(int(timeout)), *args],
                              capture_output=True, text=True, timeout=timeout + 2, check=False, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired) as problem:
        raise WindowProblem("I couldn't reach the desktop just now.") from problem
    if done.returncode != 0:
        log.info("gdbus %s failed: %s", args[:6], done.stderr.strip()[:200])
        raise WindowProblem("I couldn't reach the desktop just now.")
    return done.stdout.strip()


def available(which: Callable[[str], Optional[str]] = None) -> bool:
    """Whether her hands can reach the windows here: Windows (core/win_windows.py), or MIA OS's desktop (her
    session file says so) with gdbus."""
    import shutil

    if _on_windows():
        return True
    from core import desktop_session

    which = which or shutil.which
    return desktop_session.path_from_env() is not None and which("gdbus") is not None


def _script_file(text: str) -> Path:
    """Writes a script where only he can read it (his runtime folder), for KWin to load."""
    base = Path(os.environ.get("XDG_RUNTIME_DIR") or tempfile.gettempdir()) / "mia"
    base.mkdir(parents=True, exist_ok=True)
    path = base / f"kwin-{uuid.uuid4().hex[:12]}.js"
    path.write_text(text, encoding="utf-8")
    path.chmod(0o600)
    return path


def script_id(output: str) -> Optional[int]:
    """Pure logic. The script number in gdbus's answer to loadScript ("(3,)" or "(int32 3,)")."""
    found = re.search(r"(-?\d+)\s*,?\)", str(output or ""))
    return int(found.group(1)) if found else None


def run_script(text: str, call: Optional[Callable[[list[str]], str]] = None) -> None:
    """Loads a script into KWin, runs it, and unloads it again; the file is removed whatever happens."""
    call = call or _gdbus
    path = _script_file(text)
    name = f"mia-{path.stem}"
    try:
        number = script_id(call(["--dest", KWIN, "--object-path", "/Scripting", "--method",
                                 "org.kde.kwin.Scripting.loadScript", str(path), name]))
        if number is None or number < 0:
            raise WindowProblem("The desktop wouldn't take my instructions.")
        call(["--dest", KWIN, "--object-path", f"/Scripting/Script{number}", "--method", "org.kde.kwin.Script.run"])
    finally:
        try:
            call(["--dest", KWIN, "--object-path", "/Scripting", "--method", "org.kde.kwin.Scripting.unloadScript",
                  name])
        except WindowProblem:
            pass
        path.unlink(missing_ok=True)


def reply_of(output: str) -> Optional[str]:
    """Pure logic. The JSON text in gdbus's answer to TakeReport, which the companion sends base64-encoded so the
    answer is plain ASCII whatever a window's title holds ("('W3sia...',)"); None when there's nothing yet."""
    import base64
    import binascii

    found = re.match(r"""^\(['"]([A-Za-z0-9+/=]*)['"],\)$""", str(output or "").strip())
    if not found or not found.group(1):
        return None
    try:
        return base64.b64decode(found.group(1)).decode("utf-8")
    except (binascii.Error, UnicodeDecodeError):
        return None


def _ask(text_for: Callable[[str], str], call: Optional[Callable[[list[str]], str]] = None,
         wait: float = REPLY_WAIT, sleep: Callable[[float], None] = time.sleep):
    """Runs a script that reports back, and returns what it reported (parsed JSON)."""
    call = call or _gdbus
    token = uuid.uuid4().hex
    run_script(text_for(token), call)
    deadline = time.monotonic() + wait
    while True:
        text = reply_of(call(["--dest", COMPANION, "--object-path", "/", "--method",
                              f"{COMPANION}.TakeReport", token]))
        if text is not None:
            return json.loads(text)
        if time.monotonic() >= deadline:
            raise WindowProblem("The desktop didn't answer.")
        sleep(0.1)


def _on_windows(call=None) -> bool:
    """Whether to use Windows' own window functions (BACKEND "windows"), unless a KWin call is handed in."""
    return call is None and BACKEND == "windows"


def windows(call: Optional[Callable[[list[str]], str]] = None) -> list[dict]:
    """The ordinary windows open on the desktop, in KWin's order (on Windows, the taskbar's, front first)."""
    if _on_windows(call):
        from core import win_windows

        return win_windows.windows()
    call = call or _gdbus
    found = _ask(list_script, call)
    return [w for w in found if isinstance(w, dict) and w.get("id")]


def act(window: dict, action: str, rect: Optional[dict] = None, call: Optional[Callable[[list[str]], str]] = None) -> None:
    """Does one action to one window; WindowProblem when it's gone (on Windows, through core/win_windows.py)."""
    if _on_windows(call):
        from core import win_windows

        try:
            win_windows.act(window, action, rect)
        except win_windows.Problem as problem:
            raise WindowProblem(str(problem)) from problem
        return
    call = call or _gdbus
    answer = _ask(lambda token: act_script(token, window["id"], action, rect), call)
    if not (isinstance(answer, dict) and answer.get("ok")):
        raise WindowProblem(f"{window.get('title') or 'That window'} isn't open any more.")


# ------------------------------------------------------------------ "put it back"


def keep_layout(person: Optional[str], found: list[dict]) -> None:
    """Keeps where every window was before her change, so "put them back" can restore it."""
    with _layouts_lock:
        _layouts[person or ""] = [dict(w) for w in found]


def last_layout(person: Optional[str]) -> list[dict]:
    """The windows' places before her last change, or nothing."""
    with _layouts_lock:
        return list(_layouts.get(person or "", []))


def restore(person: Optional[str], call: Optional[Callable[[list[str]], str]] = None) -> int:
    """Puts each window still open back where it was before her last change (place, minimised or not); how many."""
    call = call or _gdbus
    before = {w["id"]: w for w in last_layout(person)}
    if not before:
        raise WindowProblem("I haven't moved any windows to put back.")
    moved = 0
    for window in windows(call):
        old = before.get(window["id"])
        if old is None:
            continue
        if old.get("minimized"):
            act(window, "minimize", call=call)
        else:
            act(window, "place", {k: old[k] for k in ("x", "y", "width", "height")}, call=call)
        moved += 1
    with _layouts_lock:
        _layouts.pop(person or "", None)
    return moved


# ------------------------------------------------------------------ closing unsaved work: his yes


def _describe_close(context, params: dict) -> str:
    """The sentence he approves for closing a window with unsaved work."""
    title = str(params.get("title") or "that window")[:80]
    return f"Close {title}, which has unsaved work; the program will ask whether to save"


def _do_close(context, params: dict) -> str:
    """Closes it (the program itself asks about saving)."""
    found = next((w for w in windows() if w["id"] == params.get("id")), None)
    if found is None:
        raise WindowProblem("That window isn't open any more.")
    act(found, "close")
    return f"Asked {found.get('title') or 'the window'} to close."


def register(action_types: dict, action_type) -> None:
    """Adds the close-with-unsaved-work card to the action contract; core/actions.py calls it with its own table and
    class, so this module imports none of MIA's stores (it runs on MIA OS's bare Python in the desktop check,
    os/poc/desktop/windows.sh)."""
    action_types["desktop.close_window"] = action_type(
        "desktop.close_window", "Close it", {"id": "the window's id from KWin", "title": "its title, as shown"},
        _describe_close, _do_close)
