---
id: K-0783
kind: lesson
title: Camping answers go last in woods_rule, after its older rows
status: confirmed
by: claude
created: 2026-12-13T11:23:05+00:00
concerns: core/woods_rules.py, core/assistant_turn.py
from: commit:f630d797
---
The camping sweep added a CAMP table to woods_rules, checked after RULES so older rows (winter warmth, ticks, trip plans, bear bags) keep their questions. Each new row was checked through woods_rule directly before adding routes, so no older row could take a new question; all 36 misses landed on the intended row first time. Heat answers name your emergency number, never a fixed one.
