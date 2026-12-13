---
id: K-0785
kind: lesson
title: Check code answers in a sweep, not just the misses
status: confirmed
by: claude
created: 2026-12-13T11:31:59+00:00
concerns: core/craft_rules.py, core/lesson_answer.py
from: commit:1deebc43
---
In the second woodworking sweep three questions already answered in code were wrong: "board feet" matched a cutting-board feet row (both words, either order), "keep wood from splitting when I screw it" matched a drying-cracks row, and a lesson took "joints without screws" and opened with screws. Each fix narrowed the older row with a leading negative lookahead or added a lesson NOT_ASKS entry, and a test keeps the older row answering its own question. An answer opening "Yes:" fits only a yes/no question; reword so it fits every way of asking.
