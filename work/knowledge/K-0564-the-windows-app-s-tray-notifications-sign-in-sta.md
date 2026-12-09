---
id: K-0564
kind: implementation
title: The Windows app's tray, notifications, sign-in start and Ask MIA hotkey (W1)
status: confirmed
by: claude
created: 2026-12-09T19:40:13+00:00
concerns: gui/windows_tray.py, core/windows_desktop.py, core/application.py
from: commit:3599958, dec:DEC-0309
---
MIA on Windows gets MIA OS's desktop layer through Windows' parts (DEC-0309). The tray (gui/windows_tray.py) lives in the same process as her window, so it listens to notification.created on the event bus directly; no companion process or IPC like Plasma's. The hotkey is RegisterHotKey with a NULL window: WM_HOTKEY lands in the GUI thread's queue, and Qt's Windows event dispatcher passes thread messages to native event filters ('windows_generic_MSG'), so a QAbstractNativeEventFilter catches it (the way QHotkey does). The sign-in start is the HKCU Run value 'MIA' running pythonw with --background; core/application._display then holds every screen (the splash skipped) until the tray opens her (show_held_screen). Closing her window is turned into hide() by an event filter the tray installs; Switch User detaches it first so the old window really closes and unsubscribes. The real tray is tested on the Windows CI runner (tests/test_windows_desktop.py's last test posts a WM_HOTKEY with PostThreadMessageW).
