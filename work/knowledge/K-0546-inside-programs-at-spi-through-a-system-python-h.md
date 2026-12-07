---
id: K-0546
kind: implementation
title: Inside programs: AT-SPI through a system-Python helper, browser rules
status: confirmed
by: claude
created: 2026-12-07T16:50:27+00:00
concerns: core/desktop_access.py, core/assistant_access_actions.py, os/files/mia-atspi
from: dec:DEC-0305, file:os/files/mia-atspi, file:core/desktop_access.py
---
DEC-0305 H3. Her venv has no GLib bindings, so os/files/mia-atspi runs with /usr/bin/python3 (python3-gobject, already in the image for the system helper) and answers one JSON line: outline TITLE, press TITLE PATH ROLE NAME, fill ... TEXT. PATH is child indexes under the window; ROLE and NAME must still match before acting, so a window that changed is never acted on blindly. A password text is never read or written. core/desktop_access.py maps AT-SPI roles onto core/browser_safety's and sorts each step with browser_safety.classify (one classification): Save/Send/Delete/Apply ask via the desktop.press card, a tab or menu runs, an OK in a window asking to delete or send asks. Programs only share controls with the a11y bus's IsEnabled on (enable()). H2's KWin path was confirmed in a real headless KWin on 2026-12-07 (spike run 47868605782: list, match, left half, maximise, minimise, focus, close, a gone window all yes).
