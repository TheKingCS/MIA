---
id: K-0674
kind: lesson
title: Home-repair sweep two: an optional subject word lets a route take another domain
status: confirmed
by: claude
created: 2026-12-11T20:46:14+00:00
concerns: core/truck_facts.py, core/assistant_turn.py, core/house_fixes.py
from: commit:c27bc5f8
---
The vehicle sweep wrote fix (a |my |the )?(?:car |truck )?door ... latch, with the car optional, so a house door that would not latch got a car latch answer. A route or row for one domain must require that domain's noun; a test now checks the house and the car each get their own.
