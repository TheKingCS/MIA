---
id: K-0549
kind: implementation
title: MIA OS orb: presence through the companion, asked each second by the widget
status: confirmed
by: claude
created: 2026-12-08T03:18:51+00:00
concerns: gui/desktop_companion.py, core/kde_theme.py
from: commit:d07749a
---
Plasma's command data source can't hear a D-Bus signal and QML D-Bus was unproven headless (D0), so the companion (gui/desktop_companion.py) reads her /api/live stream with QNetworkAccessManager (LiveReader parses SSE in any pieces), keeps the state, emits PresenceChanged for anything that can listen, and answers Presence() as 'state|words'; the orb (core/kde_theme.orb_qml) runs gdbus Presence every second and parses gdbus's ('...',) print with either quote. gdbus prints non-ASCII as '?' in a C locale; Plasma sessions are UTF-8. PresenceChanged needs ExportAllSignals in registerObject.
