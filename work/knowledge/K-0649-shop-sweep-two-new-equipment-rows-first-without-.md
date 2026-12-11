---
id: K-0649
kind: lesson
title: Shop sweep two: new equipment rows first, without taking older ones
status: confirmed
by: claude
created: 2026-12-11T09:08:14+00:00
concerns: core/equipment_rules.py, core/assistant_turn.py
from: commit:0ffa09bf
---
Eleven rows went at the top of equipment_rules.RULES with one strict route. What went wrong: two new broad rows took questions older rows answered better ("why is my tractor smoking white" from the white smoke row, "why is my generator surging" from offgrid_rules), caught by the eighty-third and power sweep tests; each new row now excludes the other's words with an anchored ^(?!...) lookahead. Chimney smoke is excluded from the engine smoke row.
