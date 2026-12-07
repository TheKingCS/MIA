---
id: K-0545
kind: implementation
title: Windows on MIA OS go through KWin scripts reporting to the companion
status: confirmed
by: claude
created: 2026-12-07T16:16:04+00:00
concerns: core/desktop_windows.py, core/assistant_window_actions.py, gui/desktop_companion.py
from: dec:DEC-0305, file:core/desktop_windows.py, file:os/poc/desktop/windows.sh
---
DEC-0305 H2. On Wayland only KWin may move other programs' windows. core/desktop_windows.py writes a short KWin script, loads it over D-Bus (org.kde.KWin /Scripting loadScript, /Scripting/Script<n> run, unloadScript) and the script calls org.mia.Desktop.WindowsReport on her companion; the runtime collects it with TakeReport, base64-encoded so gdbus's quoting can't garble a title. A script only ever holds values Python chose, each json.dumps-quoted: which window he means is matched in Python from KWin's own list. Closing a window whose title says unsaved goes on a card (desktop.close_window). The gdbus caller is resolved at call time (call=None -> _gdbus) so tests can stand in for KWin. Checked in a real headless KWin by os/poc/desktop/windows.sh in the desktop spike workflow.
