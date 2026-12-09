"""
tests.test_win_windows
========================

Her hands on his windows in the Windows app (core/win_windows.py, DEC-0309 W3): which of Windows' windows are the
taskbar's, the halves of a work area, and each action as the Windows calls it makes (through a stand-in), plus, on
Windows itself (the Windows CI), a real window of the test's own listed, arranged and closed.
"""

import sys

import pytest

from core import win_windows as ww

ROWS = [
    {"hwnd": 11, "title": "Budget 2026.xlsx - Excel", "visible": True, "rect": (0, 0, 800, 600),
     "exe": r"C:\Program Files\Microsoft Office\EXCEL.EXE"},
    {"hwnd": 12, "title": "", "visible": True},  # no title: not on the taskbar
    {"hwnd": 13, "title": "Tool palette", "visible": True, "tool": True},
    {"hwnd": 14, "title": "Save As", "visible": True, "owner": True},  # a dialog owned by another window
    {"hwnd": 15, "title": "Settings", "visible": True, "cloaked": True},  # a Store app hidden by Windows
    {"hwnd": 16, "title": "Hidden", "visible": False},
    {"hwnd": 17, "title": "*notes.txt - Notepad", "visible": True, "iconic": True, "rect": (-32000, -32000, -31840,
                                                                                            -31972),
     "exe": r"C:\Windows\notepad.exe"},
]


class Api:
    """A stand-in for Win32 that records every call."""

    def __init__(self, open_ids=(11, 17)):
        """The windows that exist, and nothing called yet."""
        self.open, self.calls = set(open_ids), []

    def is_window(self, hwnd):
        """Whether it exists."""
        return hwnd in self.open

    def iconic(self, hwnd):
        """Window 17 is minimised."""
        return hwnd == 17

    def show(self, hwnd, command):
        """Records ShowWindow."""
        self.calls.append(("show", hwnd, command))

    def focus(self, hwnd):
        """Records bringing it forward."""
        self.calls.append(("focus", hwnd))

    def work_area(self, hwnd):
        """A 1920 x 1040 work area (taskbar below)."""
        return (0, 0, 1920, 1040)

    def place(self, hwnd, x, y, width, height):
        """Records SetWindowPos."""
        self.calls.append(("place", hwnd, x, y, width, height))

    def close(self, hwnd):
        """Records WM_CLOSE."""
        self.calls.append(("close", hwnd))


def test_only_the_taskbars_windows_are_listed_in_her_usual_shape():
    found = ww.ordinary(ROWS, foreground=11)
    assert [w["id"] for w in found] == ["11", "17"]
    assert found[0] == {"id": "11", "title": "Budget 2026.xlsx - Excel", "app": "EXCEL", "minimized": False,
                        "maximized": False, "fullscreen": False, "active": True, "closeable": True,
                        "x": 0, "y": 0, "width": 800, "height": 600}
    assert found[1]["minimized"] and found[1]["app"] == "notepad" and not found[1]["active"]


def test_halves_of_the_work_area_split_it_down_the_middle():
    assert ww.half((0, 0, 1920, 1040), "left") == (0, 0, 960, 1040)
    assert ww.half((1920, 40, 3840, 1080), "right") == (2880, 40, 960, 1040)


def test_each_action_makes_the_windows_calls_he_would_with_the_mouse():
    api = Api()
    ww.act({"id": "17"}, "focus", api=api)
    assert api.calls == [("show", 17, ww.SW_RESTORE), ("focus", 17)]
    api.calls.clear()
    ww.act({"id": "11"}, "right", api=api)
    assert api.calls == [("show", 11, ww.SW_RESTORE), ("place", 11, 960, 0, 960, 1040), ("focus", 11)]
    api.calls.clear()
    ww.act({"id": "11"}, "place", {"x": 10, "y": 20, "width": 300, "height": 200}, api=api)
    assert api.calls[-1] == ("place", 11, 10, 20, 300, 200)
    ww.act({"id": "11"}, "minimize", api=api)
    ww.act({"id": "11"}, "close", api=api)
    assert api.calls[-2:] == [("show", 11, ww.SW_MINIMIZE), ("close", 11)]


def test_a_closed_window_or_an_unknown_action_is_said_not_done():
    with pytest.raises(ww.Problem, match="isn't open any more"):
        ww.act({"id": "99", "title": "Old"}, "focus", api=Api())
    with pytest.raises(ww.Problem):
        ww.act({"id": "11"}, "explode", api=Api())
    with pytest.raises(ww.Problem):
        ww.act({"id": "not a number"}, "focus", api=Api())


def test_on_windows_the_window_tools_go_to_windows_own_functions(monkeypatch):
    from core import desktop_windows as dw

    done = []
    monkeypatch.setattr(dw, "BACKEND", "windows")
    monkeypatch.setattr(ww, "windows", lambda api=None: ww.ordinary(ROWS, 11))
    monkeypatch.setattr(ww, "act", lambda window, action, rect=None, api=None: done.append((window["id"], action)))
    assert [w["id"] for w in dw.windows()] == ["11", "17"]
    dw.act({"id": "17"}, "maximize")
    assert done == [("17", "maximize")]
    assert dw.available()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own window functions (the Windows CI runs it)")
def test_a_real_window_in_another_process_is_listed_arranged_and_closed():
    import ctypes
    import time

    from tests.real_window import RealWindow

    window = RealWindow("MIA window test 4711")
    try:
        assert window.wait_for("shown"), window.said
        mine = next(w for w in ww.windows() if w["title"] == "MIA window test 4711")
        hwnd = int(mine["id"])
        ww.act(mine, "left")
        time.sleep(0.5)
        left, top, right, bottom = ww.Win32().work_area(hwnd)
        listed = next(w for w in ww.windows() if w["id"] == mine["id"])
        assert abs(listed["x"] - left) <= 16 and abs(listed["width"] - (right - left) // 2) <= 32
        ww.act(mine, "minimize")
        time.sleep(0.5)
        assert ctypes.windll.user32.IsIconic(ctypes.c_void_p(hwnd))
        ww.act(mine, "restore")
        time.sleep(0.5)
        assert not ctypes.windll.user32.IsIconic(ctypes.c_void_p(hwnd))
        ww.act(mine, "close")
        assert window.wait_for("closed"), window.said
    finally:
        problems = window.close()
    assert "Traceback" not in problems, problems
