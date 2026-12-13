---
id: K-0777
kind: lesson
title: A bare word in a row answers every question that uses it
status: confirmed
by: claude
created: 2026-12-13T08:15:34+00:00
concerns: core/crop_growing.py
from: commit:7e1777ef
---
The seedlings row in core/crop_growing.py ended in a bare \bleggy\b, so "why is my plant leggy?" (a houseplant) got grow lights 2 to 4 in above seedlings. The second houseplant sweep gave that alternative a look-ahead that skips houseplant words and added a houseplant leggy row to INDOOR_TWO, which is checked last so older rows keep their answers. Before adding a table, run each miss through grow_rule to see which older row (if any) answers it.
