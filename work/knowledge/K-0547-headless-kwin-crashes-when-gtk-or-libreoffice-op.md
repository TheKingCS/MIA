---
id: K-0547
kind: debugging
title: Headless KWin crashes when GTK or LibreOffice open with accessibility on
status: confirmed
by: claude
created: 2026-12-07T17:45:13+00:00
concerns: core/desktop_access.py, os/poc/desktop/windows.sh, gui/desktop_companion.py
from: dec:DEC-0305, file:os/poc/desktop/windows.sh, file:core/desktop_access.py
---
In the desktop spike (kwin_wayland --virtual, software GL, in a container), with the a11y bus's IsEnabled on: a GTK 3 window and LibreOffice on its kf6 front end each crashed KWin as they opened; switching accessibility on as the session started crashed KWin before any window. Qt windows, even ones open before the switch, were read and used every time. GTK 4 (zenity) and LibreOffice's GTK front end abort in the container anyway: GTK 4's icon loader runs in a bwrap sandbox the container can't make. So: accessibility is switched on only when she first reads a window (desktop_access.enable), never at login, and GTK/LibreOffice support waits on a check on real Plasma (the D9 VM or the USB stick). Runs 47876611016, 47878107214, 47879485362, 47880866007.
