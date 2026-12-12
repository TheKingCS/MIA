---
id: K-0696
kind: lesson
title: Knots and rigging sweep: leave the lesson its knots
status: confirmed
by: claude
created: 2026-12-12T03:45:12+00:00
concerns: core/woods_rules.py, core/equipment_rules.py, core/lesson_answer.py
from: commit:6729ce74
---
The bowline, clove hitch, trucker hitch and tying a load or tarp down already reach core/bushcraft knots lesson through core/lesson_answer; KNOTS in core/woods_rules.py and RIGGING in core/equipment_rules.py take only the rest. When generating a test table with a shell sed, an answer head with an apostrophe prints with double quotes and the sed misses it: check the file compiles.
