---
id: K-0557
kind: lesson
title: A desktop widget that reads her runtime must retry fast until she answers
status: confirmed
by: claude
created: 2026-12-09T15:03:13+00:00
concerns: core/kde_theme.py, os/plasma/plasmoids
from: commit:09e95dc, dec:DEC-0304
---
Plasma draws the Today card and status line at login, before mia-runtime is up; they read '{}' and, polling every five minutes, said 'MIA isn't running yet' long after she was. Each now polls every 15 s (TODAY_WAITING_MS) until her first real answer, then every five minutes (core/kde_theme.py, interval bound to whether she has answered). Seen only in the VM test's screenshot, not its checks.
