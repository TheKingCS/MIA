"""
core.win_windows
==================

MIA's hands on his windows in the Windows app (DEC-0309, docs/mia_os/MIA_WINDOWS_APP_PLAN.md W3): the Windows half of
core/desktop_windows.py, which uses this when she runs on Windows. The same list (each window's id, title, program,
whether it's minimised or in front, where it is) and the same actions (bring forward, minimise, maximise, restore,
left or right half, put at a place, close), so her six window tools, the approval card for closing unsaved work and
"put them back" work unchanged (core/assistant_window_actions.py).

**How:** Windows lets one program arrange another's windows, so this calls Windows' own window functions through
ctypes (no extra library): EnumWindows for the list (the windows the taskbar shows: visible, titled, not a tool
window, not owned by another, not cloaked like a hidden Store app's), ShowWindow, SetWindowPos and the monitor's work
area (above the taskbar) to arrange, and WM_CLOSE to close (the program itself then asks about unsaved work).
Bringing a window forward uses the usual Alt tap first, since Windows lets only the program he last used take the
foreground.

`Win32` is the only part that touches Windows; everything else takes an object with its methods, so the pure parts
(`ordinary`, `half`, `act`) are tested anywhere with a stand-in.
"""

from __future__ import annotations

from pathlib import PureWindowsPath
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

SW_MAXIMIZE, SW_MINIMIZE, SW_RESTORE = 3, 6, 9
WM_CLOSE = 0x0010
GWL_EXSTYLE = -20
WS_EX_TOOLWINDOW = 0x00000080
GW_OWNER = 4
DWMWA_CLOAKED = 14
SWP_NOZORDER, SWP_NOACTIVATE = 0x0004, 0x0010
VK_MENU, KEYEVENTF_KEYUP = 0x12, 0x0002


class Problem(RuntimeError):
    """Why she couldn't do that with a window (core/desktop_windows turns it into its WindowProblem)."""


# ------------------------------------------------------------------ pure parts


def ordinary(rows: list[dict], foreground: int) -> list[dict]:
    """Pure logic. The windows he'd see on the taskbar, from EnumWindows' rows (hwnd, title, visible, tool, owner,
    cloaked, iconic, maximized, rect (left, top, right, bottom), exe), in Windows' order (front first), in
    core/desktop_windows' shape: id, title, app, minimized, fullscreen, active, closeable, x, y, width, height."""
    out = []
    for row in rows:
        title = " ".join(str(row.get("title") or "").split())
        if not row.get("visible") or not title or row.get("tool") or row.get("owner") or row.get("cloaked"):
            continue
        left, top, right, bottom = row.get("rect") or (0, 0, 0, 0)
        exe = PureWindowsPath(str(row.get("exe") or "")).stem
        out.append({"id": str(row["hwnd"]), "title": title, "app": exe, "minimized": bool(row.get("iconic")),
                    "maximized": bool(row.get("maximized")), "fullscreen": False,
                    "active": row["hwnd"] == foreground, "closeable": True,
                    "x": int(left), "y": int(top), "width": int(right - left), "height": int(bottom - top)})
    return out


def half(area: tuple, side: str) -> tuple:
    """Pure logic. The left or right half of a work area (left, top, right, bottom) as (x, y, width, height)."""
    left, top, right, bottom = area
    width = (right - left) // 2
    return (left if side == "left" else left + width, top, width, bottom - top)


def act(window: dict, action: str, rect: Optional[dict] = None, api=None) -> None:
    """Does one of core/desktop_windows.ACTIONS to one window through `api` (Win32 by default); Problem when the
    window is gone or the action unknown."""
    api = api or Win32()
    try:
        hwnd = int(window["id"])
    except (KeyError, TypeError, ValueError) as problem:
        raise Problem("I don't know that window.") from problem
    if not api.is_window(hwnd):
        raise Problem(f"{window.get('title') or 'That window'} isn't open any more.")
    if action == "focus":
        if api.iconic(hwnd):
            api.show(hwnd, SW_RESTORE)
        api.focus(hwnd)
    elif action == "minimize":
        api.show(hwnd, SW_MINIMIZE)
    elif action == "maximize":
        api.show(hwnd, SW_MAXIMIZE)
        api.focus(hwnd)
    elif action == "restore":
        api.show(hwnd, SW_RESTORE)
        api.focus(hwnd)
    elif action in ("left", "right"):
        api.show(hwnd, SW_RESTORE)
        api.place(hwnd, *half(api.work_area(hwnd), action))
        api.focus(hwnd)
    elif action == "place":
        rect = rect or {}
        api.show(hwnd, SW_RESTORE)
        api.place(hwnd, int(rect.get("x", 0)), int(rect.get("y", 0)), int(rect.get("width", 800)),
                  int(rect.get("height", 600)))
    elif action == "close":
        api.close(hwnd)
    else:
        raise Problem(f"I can't do {action!r} to a window.")


def windows(api=None) -> list[dict]:
    """The windows on his taskbar, front first (`ordinary`)."""
    api = api or Win32()
    return ordinary(api.rows(), api.foreground())


# ------------------------------------------------------------------ Windows itself


class Win32:
    """Windows' window functions through ctypes (only on Windows)."""

    def __init__(self) -> None:
        """Loads user32, dwmapi and kernel32, and says which of their answers are handles."""
        import ctypes

        self.ctypes = ctypes
        self.user32 = ctypes.windll.user32
        self.dwm = ctypes.windll.dwmapi
        self.kernel32 = ctypes.windll.kernel32
        from ctypes import wintypes

        # Handles are pointer-sized: said so, or ctypes would cut them to 32 bits.
        self.user32.GetForegroundWindow.restype = wintypes.HWND
        self.user32.MonitorFromWindow.restype = wintypes.HANDLE
        self.user32.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
        self.user32.GetWindow.restype = wintypes.HWND
        self.user32.GetWindow.argtypes = [wintypes.HWND, wintypes.UINT]
        self.kernel32.OpenProcess.restype = wintypes.HANDLE
        self.HWND = wintypes.HWND

    def _exe(self, hwnd: int) -> str:
        """The program's file for a window ("C:\\...\\EXCEL.EXE"), or ""."""
        from ctypes import wintypes

        pid = wintypes.DWORD()
        self.user32.GetWindowThreadProcessId(self.HWND(hwnd), self.ctypes.byref(pid))
        process = self.kernel32.OpenProcess(0x1000, False, pid.value)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not process:
            return ""
        try:
            size = wintypes.DWORD(1024)
            buffer = self.ctypes.create_unicode_buffer(size.value)
            if self.kernel32.QueryFullProcessImageNameW(process, 0, buffer, self.ctypes.byref(size)):
                return buffer.value
            return ""
        finally:
            self.kernel32.CloseHandle(process)

    def rows(self) -> list[dict]:
        """Every top-level window, in Windows' order, as `ordinary` reads them."""
        from ctypes import wintypes

        found = []
        callback_type = self.ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def each(hwnd, _param):
            """One window's row."""
            hwnd = self.HWND(hwnd)
            length = self.user32.GetWindowTextLengthW(hwnd)
            buffer = self.ctypes.create_unicode_buffer(length + 1)
            self.user32.GetWindowTextW(hwnd, buffer, length + 1)
            cloaked = wintypes.DWORD()
            self.dwm.DwmGetWindowAttribute(hwnd, DWMWA_CLOAKED, self.ctypes.byref(cloaked), 4)
            rect = wintypes.RECT()
            self.user32.GetWindowRect(hwnd, self.ctypes.byref(rect))
            visible = bool(self.user32.IsWindowVisible(hwnd))
            found.append({"hwnd": int(hwnd.value or 0), "title": buffer.value, "visible": visible,
                          "tool": bool(self.user32.GetWindowLongW(hwnd, GWL_EXSTYLE) & WS_EX_TOOLWINDOW),
                          "owner": bool(self.user32.GetWindow(hwnd, GW_OWNER)), "cloaked": bool(cloaked.value),
                          "iconic": bool(self.user32.IsIconic(hwnd)), "maximized": bool(self.user32.IsZoomed(hwnd)),
                          "rect": (rect.left, rect.top, rect.right, rect.bottom),
                          "exe": self._exe(hwnd.value or 0) if visible and length else ""})
            return True

        self.user32.EnumWindows(callback_type(each), 0)
        return found

    def foreground(self) -> int:
        """The window in front."""
        return int(self.user32.GetForegroundWindow() or 0)

    def is_window(self, hwnd: int) -> bool:
        """Whether that window still exists."""
        return bool(self.user32.IsWindow(self.HWND(hwnd)))

    def iconic(self, hwnd: int) -> bool:
        """Whether it's minimised."""
        return bool(self.user32.IsIconic(self.HWND(hwnd)))

    def show(self, hwnd: int, command: int) -> None:
        """ShowWindow: minimise, maximise or restore."""
        self.user32.ShowWindow(self.HWND(hwnd), command)

    def focus(self, hwnd: int) -> None:
        """Brings it to the front: an Alt tap first, so Windows lets her take the foreground for him."""
        self.user32.keybd_event(VK_MENU, 0, 0, 0)
        self.user32.keybd_event(VK_MENU, 0, KEYEVENTF_KEYUP, 0)
        self.user32.SetForegroundWindow(self.HWND(hwnd))

    def work_area(self, hwnd: int) -> tuple:
        """The work area (above the taskbar) of the monitor the window is on, as (left, top, right, bottom)."""
        from ctypes import wintypes

        class MONITORINFO(self.ctypes.Structure):
            """GetMonitorInfoW's answer."""

            _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT), ("rcWork", wintypes.RECT),
                        ("dwFlags", wintypes.DWORD)]

        monitor = self.user32.MonitorFromWindow(hwnd, 2)  # MONITOR_DEFAULTTONEAREST
        info = MONITORINFO()
        info.cbSize = self.ctypes.sizeof(MONITORINFO)
        self.user32.GetMonitorInfoW(monitor, self.ctypes.byref(info))
        work = info.rcWork
        return (work.left, work.top, work.right, work.bottom)

    def place(self, hwnd: int, x: int, y: int, width: int, height: int) -> None:
        """Moves and sizes it."""
        self.user32.SetWindowPos(self.HWND(hwnd), None, x, y, width, height, SWP_NOZORDER | SWP_NOACTIVATE)

    def close(self, hwnd: int) -> None:
        """Asks it to close, as its X button does (the program asks about unsaved work itself)."""
        self.user32.PostMessageW(self.HWND(hwnd), WM_CLOSE, 0, 0)
