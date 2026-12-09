---
id: K-0566
kind: implementation
title: The Windows app's hands: windows through Win32, controls through UI Automation (W3)
status: confirmed
by: claude
created: 2026-12-09T20:19:05+00:00
concerns: core/win_windows.py, core/win_controls.py, core/desktop_windows.py, core/desktop_access.py
from: dec:DEC-0309
---
On Windows her six window tools and her controls tools are unchanged; underneath, core/desktop_windows.BACKEND is 'windows' and its windows()/act() call core/win_windows.py (EnumWindows filtered to what the taskbar shows: visible, titled, not WS_EX_TOOLWINDOW, unowned, not DWM-cloaked; ShowWindow, SetWindowPos on the monitor's work area, WM_CLOSE), and core/desktop_access's outline/press/fill call core/win_controls.py (UI Automation via comtypes, the control view walked, answers in mia-atspi's shape and role names, a control acted on only while its role and name match). Two traps: ctypes passes plain ints as 32-bit, so handles go through wintypes.HWND and restype is set; and a UI Automation client must not read a window owned by its own UI thread (it can hang), so the Windows CI test drives UIA from a subprocess while the test pumps Qt. Tests that fake KWin or mia-atspi pin BACKEND to 'kwin' so the Windows CI doesn't reach real windows. comtypes is in requirements.txt with a win32 marker and in os/lock_requirements.IMAGE_EXCLUDED.
