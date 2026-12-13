---
id: K-0776
kind: lesson
title: Check for an older answer before writing a new row
status: confirmed
by: claude
created: 2026-12-13T07:47:11+00:00
concerns: core/truck_facts.py
from: commit:d096fa69
---
In the second car care sweep, five of the sixteen misses (shaking brakes, a windshield chip, foggy headlights, worn tires, tread) already had answers in core/truck_facts.py whose patterns were only narrower than the question. Putting the new CAR_CARE table first duplicated them and broke four older sweep tests. The fix: put the new table last, probe each miss through each older table, widen the older row where it already says the right thing, and keep only true gaps in the new table.
