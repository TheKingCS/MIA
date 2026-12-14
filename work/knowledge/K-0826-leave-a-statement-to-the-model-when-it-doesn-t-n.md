---
id: K-0826
kind: lesson
title: Leave a statement to the model when it doesn't name the thing an answer is for
status: confirmed
by: claude
created: 2026-12-14T03:37:59+00:00
concerns: core/assistant_turn.py, core/equipment_rules.py
from: commit:330ca94c
---
In an eighth mixed sweep (2026-12-14), 'my saw blade is dull' could reach the hand saw sharpening row, but the person may mean a chainsaw, a circular saw or a bandsaw, and a hand saw's filing steps would be wrong for each. It stays the model's, with a test saying so. Likewise 'my tractor won't start' had been reaching the diesel cold-start row through a broad pattern; a new row for a tractor that won't start (safety switches, battery, fuel, glow plugs) excludes cold words, so the cold question keeps its own answer.
