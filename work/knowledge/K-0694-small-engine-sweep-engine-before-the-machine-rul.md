---
id: K-0694
kind: lesson
title: Small engine sweep: ENGINE before the machine rules
status: confirmed
by: claude
created: 2026-12-12T02:58:32+00:00
concerns: core/equipment_rules.py, core/assistant_turn.py
from: commit:1004158b
---
core/equipment_rules.py ENGINE is checked before RULES. Older rows keep carburetor cleaning, oil changes, blades, spark plugs, surging, smoke, winter storage, stabilizer, chain tension, bar oil, restringing and pull cords. Watch word order in patterns: "why won't my riding mower move" puts the negation before the machine, and "run then die" needs dies? not dies.
