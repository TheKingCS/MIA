---
id: K-0567
kind: implementation
title: Her mouse and keyboard on Windows (H4 part two)
status: confirmed
by: claude
created: 2026-12-09T20:42:17+00:00
concerns: core/desktop_hands.py, core/assistant_window_actions.py
from: commit:a07d18ca, dec:DEC-0305
---
core/desktop_hands.py: the vision model finds a point on one screenshot (JSON answer, x/y or bbox), scaled to the virtual screen; SetCursorPos + SendInput (KEYEVENTF_UNICODE, UTF-16 surrogate pairs) through ctypes. Clicks are sorted by browser_safety.classify as a button with the named target: only plainly harmless names (OK, Cancel, Next...) run straight; unknown names become a desktop.click card and on approval she looks again, since the screen may have changed. Keys in COMMIT_KEYS (Enter, Ctrl+S, Delete, Alt+F4...) become a desktop.keys card. Typing checks UI Automation's CurrentIsPassword first. Lesson: the browser gate treats unknown names as commit, so most clicks ask; deliberate for a hands-anywhere tool.
