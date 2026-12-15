---
id: K-0865
kind: lesson
title: A floor runs before every route: check one doesn't already answer before routing
status: confirmed
by: claude
created: 2026-12-15T00:45:20+00:00
concerns: core/truck_facts.py, core/shelter_floor.py, core/assistant_turn.py
from: commit:3e2faff7
---
A forty-third mixed sweep routed car troubles to truck_rule. 'The truck is stuck in the mud' still got shelter_floor's stranded-in-snow answer, because floors run before routes and that floor hears mud on purpose; the route was dropped and the case left to Zac. Probe after routing and read every answer. Also: a trailer lights row duplicated an older wiring row, and two old tests had recorded 'my car won't start' getting nothing (a record, not an intent), so they were updated to the new answer.
