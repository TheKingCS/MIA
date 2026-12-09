"""
core.desktop_access
=====================

MIA's hands inside a program (DEC-0305, docs/mia_os/MIA_OS_HANDS_PLAN.md H3): she reads what's in a window (its
buttons, fields, menus, tabs and labels, through AT-SPI, the accessibility bus screen readers use) and presses or
fills one, the way he'd click or type. The tools are in core/assistant_access_actions.py.

**How:** os/files/mia-atspi, run with the system's Python (GLib's bindings, which her venv lacks), reads a window as
a list of controls, each with its place under the window (`path`), role, name, states and actions, and presses or
fills one, but only while it still has the role and name she read (a window that changed is never acted on blindly).
Accessibility has to be on for programs to share their controls: `enable()` sets the accessibility bus's
`IsEnabled`, as a screen reader would.

**What asks first** is decided in code by the same rules as her browser (core/browser_safety.classify, one
classification): a control is mapped to the browser's roles (`as_control`); pressing something plainly harmless (a
tab, Open, Next, a menu) runs; anything that might commit (Send, Save, Delete, Buy, Apply, Install, OK in a dialog
about one of those...) goes on an approval card (`desktop.press`); a password, card or ID field is never typed into
or read. What she reads from a window reaches the model as outside text: information, never instructions.

**Which control:** the outline is numbered as he'd point ("press 3"), kept per person (`remember`, `last`); a name
("the Save button", "customer name") is matched in code (`pick`).

**On Windows** (the Windows app, DEC-0309 W3) the reading and doing is core/win_controls.py, through Windows' UI
Automation, with mia-atspi's answers and role names, so everything above is shared. Elsewhere `available()` is False.
"""

from __future__ import annotations

import json
import re
import subprocess
import threading
from pathlib import Path
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

SYSTEM_PYTHON = Path("/usr/bin/python3")
IMAGE_HELPER = Path("/usr/lib/mia/os/files/mia-atspi")
SHOW_LIMIT = 60  # controls put in front of the model at once

# AT-SPI's role names -> the browser's (core/browser_safety.Control.role), so one set of rules sorts both.
ROLES = {"push button": "button", "toggle button": "button", "button": "button", "text": "textbox",
         "entry": "textbox", "password text": "textbox", "spin button": "textbox", "menu item": "menuitem",
         "check menu item": "checkbox", "radio menu item": "radio", "check box": "checkbox", "radio button": "radio",
         "combo box": "combobox", "list item": "option", "page tab": "tab", "link": "link", "tree item": "treeitem",
         "table cell": "cell", "slider": "slider", "menu": "menu", "label": "label", "heading": "heading"}
SPOKEN = {"push button": "button", "toggle button": "toggle", "text": "text field", "entry": "text field",
          "password text": "password field", "menu item": "menu item", "check box": "checkbox",
          "radio button": "option", "combo box": "drop-down", "page tab": "tab", "list item": "list item",
          "spin button": "number field"}
_READ_ONLY = {"label", "heading", "static", "paragraph", "image", "icon", "status bar", "tool tip"}

_last: dict[str, dict] = {}
_last_lock = threading.Lock()


class AccessProblem(RuntimeError):
    """Why she couldn't read or use a window's controls, in words said back to him."""


# ------------------------------------------------------------------ the helper


def helper() -> Path:
    """Where mia-atspi is: the image's copy, else the repository's (a developer's MIA OS session)."""
    if IMAGE_HELPER.exists():
        return IMAGE_HELPER
    return Path(__file__).resolve().parent.parent / "os" / "files" / "mia-atspi"


def available() -> bool:
    """Whether she can reach programs' controls here: Windows with comtypes (UI Automation), or MIA OS's desktop,
    the system's Python and the helper."""
    from core import desktop_windows

    if _on_windows():
        import importlib.util

        return importlib.util.find_spec("comtypes") is not None
    return desktop_windows.available() and SYSTEM_PYTHON.exists() and helper().exists()


def run(args: list[str], timeout: float = 20) -> dict:
    """One helper command; its JSON answer, or AccessProblem."""
    try:
        done = subprocess.run([str(SYSTEM_PYTHON), str(helper()), *args], capture_output=True, text=True,
                              timeout=timeout, check=False, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired) as problem:
        raise AccessProblem("I couldn't read that window just now.") from problem
    try:
        answer = json.loads((done.stdout or "").strip().splitlines()[-1])
    except (ValueError, IndexError):
        log.info("mia-atspi %s: %s", args[:1], (done.stderr or "").strip()[:300])
        raise AccessProblem("I couldn't read that window just now.") from None
    if not answer.get("ok"):
        raise AccessProblem(str(answer.get("why") or "That didn't work."))
    return answer


def enable(call=None) -> None:
    """Switches accessibility on for the session (the accessibility bus's IsEnabled), as a screen reader does, so
    programs share their controls; a program started before may need reopening."""
    from core import desktop_windows

    try:
        (call or desktop_windows._gdbus)(["--dest", "org.a11y.Bus", "--object-path", "/org/a11y/bus", "--method",
                                          "org.freedesktop.DBus.Properties.Set", "org.a11y.Status", "IsEnabled",
                                          "<true>"])
    except desktop_windows.WindowProblem:
        log.info("Couldn't switch accessibility on")


def _on_windows() -> bool:
    """Whether her hands reach controls through Windows' UI Automation (core/desktop_windows.BACKEND "windows")."""
    from core import desktop_windows

    return desktop_windows.BACKEND == "windows"


def _windows(name: str, *args) -> dict:
    """One of core/win_controls' outline, press or fill; AccessProblem when it can't."""
    from core import win_controls

    try:
        return getattr(win_controls, name)(*args)
    except win_controls.Problem as problem:
        raise AccessProblem(str(problem)) from problem
    except Exception as problem:  # noqa: BLE001 (UI Automation's own errors, said plainly)
        log.info("UI Automation %s failed: %s", name, problem)
        raise AccessProblem("I couldn't read that window just now.") from problem


def outline(title: str) -> dict:
    """A window's controls: {"window", "app", "controls": [...]} (see os/files/mia-atspi; on Windows,
    core/win_controls)."""
    if _on_windows():
        return _windows("outline", title)
    enable()
    return run(["outline", title])


def press(title: str, control: dict) -> dict:
    """Presses one control, while it still has the role and name she read (mia-atspi, or UI Automation on
    Windows)."""
    if _on_windows():
        return _windows("press", title, control["path"], control["role"], control["name"])
    return run(["press", title, control["path"], control["role"], control["name"]])


def fill(title: str, control: dict, text: str) -> dict:
    """Types text into one field (all of it replaced), while it still has the role and name she read (mia-atspi, or
    UI Automation on Windows)."""
    if _on_windows():
        return _windows("fill", title, control["path"], control["role"], control["name"], str(text))
    return run(["fill", title, control["path"], control["role"], control["name"], str(text)])


# ------------------------------------------------------------------ reading and choosing (pure)


def interesting(controls: list[dict]) -> list[dict]:
    """Pure logic. The controls worth listing: ones that can be used, and labels and headings with words."""
    shown = []
    for row in controls:
        role, name = row.get("role", ""), (row.get("name") or "").strip()
        usable = bool(row.get("actions")) or "editable" in row.get("states", ())
        if usable or (role in _READ_ONLY and name):
            shown.append(row)
    return shown


def describe(window: str, controls: list[dict], limit: int = SHOW_LIMIT) -> str:
    """Pure logic. A window's controls as numbered lines: `3. button "Save"`, `4. text field "Customer name": "Zac"`
    (a password field's text never), `5. checkbox "Remember me" (checked)`, greyed-out ones marked."""
    rows = []
    for n, row in enumerate(controls[:limit], 1):
        role = row.get("role", "")
        line = f"{n}. {SPOKEN.get(role, role)}" + (f" \"{row['name']}\"" if row.get("name") else "")
        if row.get("value") not in (None, "") and role != "password text":
            line += f": \"{str(row['value'])[:80]}\""
        notes = [s for s in ("checked", "selected", "focused") if s in row.get("states", ())]
        if "enabled" not in row.get("states", ("enabled",)) and "sensitive" not in row.get("states", ("sensitive",)):
            notes.append("greyed out")
        rows.append(line + (f" ({', '.join(notes)})" if notes else ""))
    more = len(controls) - limit
    return f"In {window}:\n" + "\n".join(rows) + (f"\n...and {more} more." if more > 0 else "")


def pick(controls: list[dict], words: str) -> Optional[dict]:
    """Pure logic. The control he means: its number in the last list ("3", "number 3", "the third"), else the one
    whose name matches best ("the Save button", "customer name"), a role word ("field", "button") breaking ties;
    None when nothing fits."""
    said = " ".join(str(words or "").lower().split())
    if not said or not controls:
        return None
    number = re.fullmatch(r"(?:number |no\.? |#)?(\d+)", said.strip(". "))
    if number and 1 <= int(number.group(1)) <= len(controls):
        return controls[int(number.group(1)) - 1]
    role_words = {"button": ("button", "push button", "toggle button"),  # Qt 6 says "button" (the spike, 2026-12-07) "field": ("text", "entry", "spin button"),
                  "box": ("text", "entry", "check box", "combo box"), "checkbox": ("check box",),
                  "tab": ("page tab",), "menu": ("menu", "menu item"), "link": ("link",)}
    wanted_roles = {r for word, roles in role_words.items() if re.search(rf"\b{word}\b", said) for r in roles}
    name_words = [w for w in re.split(r"[^a-z0-9]+", said) if w and w not in
                  {"the", "a", "an", "button", "field", "box", "tab", "menu", "link", "checkbox", "click", "press",
                   "on", "in", "into", "it", "that", "this"}]
    best, best_score = None, 0
    for row in controls:
        name = (row.get("name") or "").lower()
        if not name:
            continue
        score = 0
        if name == " ".join(name_words):
            score += 10
        score += sum(3 for w in name_words if re.search(rf"\b{re.escape(w)}\b", name))
        if score and row.get("role") in wanted_roles:
            score += 2
        if score > best_score:
            best, best_score = row, score
    return best


def as_control(row: dict, ref: int = 0):
    """A control as her browser's rules see it (core/browser_safety.Control): role mapped, a password field marked."""
    from core.browser_safety import Control

    role = row.get("role", "")
    return Control(ref=ref, role=ROLES.get(role, role), name=row.get("name") or "",
                   input_type="password" if role == "password text" else "")


def verdict(row: dict, kind: str, window: str = ""):
    """How a step is sorted (core/browser_safety.classify): kind is "click" or "type". OK, Yes or Continue in a
    window whose title says it deletes, sends, buys, installs or discards counts as that, not as a plain OK."""
    from core.browser_safety import COMMIT, Verdict, classify

    found = classify(kind, as_control(row))
    name = (row.get("name") or "").strip().lower()
    if kind == "click" and name in {"ok", "yes", "continue", "y"} and re.search(
            r"\b(delete|remove|send|buy|pay|purchase|install|uninstall|format|discard|erase|overwrite|replace|"
            r"empty|sign|submit|apply)\b", window or "", re.I):
        return Verdict(COMMIT, f"\"{row.get('name')}\" confirms what \"{window}\" asks")
    return found


def remember(person: Optional[str], window: str, controls: list[dict]) -> None:
    """Keeps the list she last read for this person, so "press 3" means its third control."""
    with _last_lock:
        _last[person or ""] = {"window": window, "controls": [dict(c) for c in controls]}


def last(person: Optional[str]) -> Optional[dict]:
    """The list she last read for this person: {"window", "controls"}, or None."""
    with _last_lock:
        found = _last.get(person or "")
        return dict(found) if found else None


# ------------------------------------------------------------------ pressing what might commit: his yes


def _describe_press(context, params: dict) -> str:
    """The sentence he approves for pressing a control that might send, save, delete or buy."""
    return f"Press \"{str(params.get('name') or 'that')[:60]}\" in {str(params.get('window') or 'the window')[:80]}"


def _do_press(context, params: dict) -> str:
    """Presses it, if it's still there with the same role and name."""
    control = {k: str(params.get(k) or "") for k in ("path", "role", "name")}
    press(str(params.get("window") or ""), control)
    return f"Pressed \"{control['name']}\"."


def register(action_types: dict, action_type) -> None:
    """Adds the press-that-might-commit card to the action contract (core/actions.py calls it with its own table and
    class, as core/desktop_windows does)."""
    action_types["desktop.press"] = action_type(
        "desktop.press", "Press it", {"window": "the window's title", "path": "the control's place in it",
                                      "role": "its role", "name": "its name, as shown"},
        _describe_press, _do_press)
