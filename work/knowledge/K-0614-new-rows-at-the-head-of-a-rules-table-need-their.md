---
id: K-0614
kind: lesson
title: New rows at the head of a RULES table need their nouns, or they shadow the table
status: confirmed
by: claude
created: 2026-12-10T18:36:17+00:00
concerns: core/kitchen_making.py, core/assistant_turn.py, tests/test_cooking_sweep.py
from: commit:ded671b6
---
Cooking sweep 2026-12-10: the first draft of the food-left-out row matched any 'left ... out ... overnight' (butter on the counter, jars left to seal) and sat first in kitchen_making.RULES; the raw-meat row took 'cooked chicken' (3 to 4 days, not 1 to 2); the gravy row took 'sausage gravy', which an older sweep keeps away. Older sweep tests (seventy-eighth, hundred-eighth) caught two of these. Fix: each new row names its foods and excludes the near-miss nouns (cooked, leftovers, sausage gravy).
