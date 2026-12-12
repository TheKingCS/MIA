---
id: K-0709
kind: lesson
title: A general tapping row took the foraging sweep birch question
status: confirmed
by: claude
created: 2026-12-12T08:46:49+00:00
concerns: core/woods_rules.py, core/making_facts.py, tests/test_sugarbush_grain_sweep.py
from: commit:e0493092
---
In the sugarbush sweep, a new first-checked row for tapping other trees listed birch, and took "can I tap a birch tree?" from the older foraging row; the foraging sweep test caught it. When a new table is checked first, leave out any subject an older row already answers, and run every *sweep* test before committing.
