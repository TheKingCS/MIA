---
id: K-0943
kind: lesson
title: Another page's class names reach yours: scope a new grid under its own parent
status: confirmed
by: claude
created: 2026-12-30T10:46:16+00:00
concerns: web/flow.css, web/week.js, web/missions.js, core/calendar_week.py, core/goals.py, core/focus_timer.py
from: dec:DEC-0318
---
The Calendar's week drew stray gaps because concept.css already had a .week-grid (the fitness plan's), and the account button stayed square because its wrapper, .account-menu, takes the floating glass tier. Before naming a class, grep web/*.css for it, and scope a page's own pieces under a parent only that page has. A goal is a mission with target_date and a drag is event.move: both reuse the record they show, so Missions, voice and undo already knew them.
