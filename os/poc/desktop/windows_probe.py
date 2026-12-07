"""
os.poc.desktop.windows_probe
==============================

The check of her hands on the desktop's windows (DEC-0305 H2, docs/mia_os/MIA_OS_HANDS_PLAN.md), run inside a real
KWin by os/poc/desktop/windows.sh: with two test windows open ("Budget 2026.ods — probe" and "Field notes — probe")
and her companion answering on the session bus, core/desktop_windows.py lists them, puts one on the left half,
maximises it, minimises it, brings it back, and closes the other, reading KWin's list after each step to see it
really happened. Prints one "H2 <check>: yes|no (...)" line each; never raises (a "no" is the finding).

    PYTHONPATH=/repo python3 windows_probe.py   # inside the KWin session windows.sh starts
"""

import sys
import time
import traceback

from core import desktop_windows as dw


def say(check: str, ok: bool, detail: str = "") -> None:
    """One finding line."""
    print(f"H2 {check}: {'yes' if ok else 'no'}" + (f" ({detail})" if detail else ""), flush=True)


def find(title_word: str):
    """The test window whose title holds the word, from KWin's list now."""
    return next((w for w in dw.windows() if title_word in w["title"]), None)


def open_folder() -> int:
    """H1 on the desktop: her "open my home folder" (core/computer_files.open_path), then the file manager's window
    looked for in KWin's list. Run last (`windows_probe.py open`): opening Dolphin crashed this headless KWin once
    (2026-12-07), and a crash loses every check after it."""
    from pathlib import Path

    from core import computer_files

    before = {w["id"] for w in dw.windows()}
    try:
        said = computer_files.open_path(Path.home())
    except computer_files.FileProblem as problem:
        said = f"refused: {problem}"
    opened = []
    for _ in range(15):
        opened = [w for w in dw.windows() if w["id"] not in before]
        if opened:
            break
        time.sleep(1)
    print(f"H1 open-folder: {'yes' if opened else 'no'} ({said}; new: "
          f"{', '.join(w['app'] + ' ' + w['title'] for w in opened) or 'none'})", flush=True)
    return 0


def main() -> int:
    """Each step, read back from KWin's own list."""
    try:
        found = []
        for _ in range(20):  # the test windows take a moment to map
            found = dw.windows()
            if sum("probe" in w["title"] for w in found) >= 2:
                break
            time.sleep(1)
        say("list", sum("probe" in w["title"] for w in found) >= 2, dw.describe(found))
        budget = dw.match(found, "the budget spreadsheet")
        say("match", budget is not None and "Budget" in budget["title"], budget["title"] if budget else "none")
        if budget is None:
            return 0
        dw.act(budget, "left")
        time.sleep(1)
        now = find("Budget")
        say("left-half", bool(now) and now["x"] <= 5 and 800 <= now["width"] <= 1000,
            f"x={now and now['x']} width={now and now['width']}")
        dw.act(budget, "maximize")
        time.sleep(1)
        now = find("Budget")
        say("maximize", bool(now) and now["width"] >= 1800, f"width={now and now['width']}")
        dw.act(budget, "minimize")
        time.sleep(1)
        now = find("Budget")
        say("minimize", bool(now) and now["minimized"], f"minimized={now and now['minimized']}")
        dw.act(budget, "focus")
        time.sleep(1)
        now = find("Budget")
        say("focus", bool(now) and not now["minimized"] and now["active"],
            f"minimized={now and now['minimized']} active={now and now['active']}")
        notes = find("Field notes")
        if notes is not None:
            dw.act(notes, "close")
            time.sleep(2)
            say("close", find("Field notes") is None)
        try:
            dw.act({"id": "{00000000-0000-0000-0000-000000000000}", "title": "gone"}, "focus")
            say("gone-window-said", False, "no problem raised")
        except dw.WindowProblem as problem:
            say("gone-window-said", True, str(problem))
    except Exception as problem:  # noqa: BLE001 - the finding, not a crash
        say("ran", False, f"{type(problem).__name__}: {problem}")
        traceback.print_exc()
    return 0


if __name__ == "__main__":
    sys.exit(open_folder() if sys.argv[1:] == ["open"] else main())
