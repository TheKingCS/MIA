---
id: K-0933
kind: lesson
title: Each page wears its own look; a picked theme overrides
status: confirmed
by: claude
created: 2026-12-16T11:07:49+00:00
concerns: core/themes.py, core/appearance.py, web/shell.js, web/studio.js
from: commit:37a44c5b, dec:DEC-0312
---
DEC-0312: core/themes.AREA_LOOKS maps every area id to a built-in theme (Garage Steel, Homestead walnut and parchment...). The setting display.theme holds PAGES ("pages") or nothing while pages wear their own looks; theme_of still returns DEFAULT_THEME then, so the room, glasses and Studio keep one theme. appearance.for_shell sends pages (area to theme id) and page_themes (each theme once, with the person's colour scheme): sending a full theme per area made the shell example 1,300 lines and every page load heavier. web/shell.js areaHere picks the area (hub param, index is the Dashboard, else the area listing the app or page) and merges the look over display.theme, keeping layout, effects and ambient. The Theme Studio previews the theme being edited on its own page, so it shows Aquatic, not Settings' Stark: that is intended.
