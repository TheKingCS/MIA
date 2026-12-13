---
id: K-0805
kind: lesson
title: Side-project sweep: most misses already had answers, only no route
status: confirmed
by: claude
created: 2026-12-13T18:24:43+00:00
concerns: core/woods_rules.py, core/making_facts.py, core/land_rules.py, core/assistant_turn.py
from: commit:70e94baa
---
Of 8 maple, mushroom and walnut questions that went to the model, 6 had rows in woods_rules and making_facts already; only the route block was missing. Check each miss against the rule tables before writing a row. A new planting row for walnut trees first took "why will nothing grow under my walnut tree?" because grow and walnut tree were both in it: a lookahead now keeps under/near/beside questions on the juglone row.
