---
id: K-0637
kind: lesson
title: Kitchen sweep: a top-level | in a row's pattern matches everything after it
status: confirmed
by: claude
created: 2026-12-11T04:50:55+00:00
concerns: core/kitchen_making.py, core/assistant_turn.py
from: commit:2cbdeb9f
---
12 of 40 food questions went to the model; core/kitchen_making got 12 rows at the end of RULES and a strict making_food route. Two catches: the knife row was first written '...knife|knives\b', where the bare alternation would have answered any sentence with 'knives' in it, so it is now grouped. A broad 'smoke ... brisket' row took 'what temperature do I smoke brisket to?', which an older sweep keeps for the meat temperature tool; the row now needs 'how do I smoke a brisket' with no temperature word. Water glassing is said as untested by the USDA.
