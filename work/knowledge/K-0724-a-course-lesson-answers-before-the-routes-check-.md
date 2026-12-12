---
id: K-0724
kind: lesson
title: A course lesson answers before the routes: check lesson_answer.find too
status: confirmed
by: claude
created: 2026-12-12T14:17:48+00:00
concerns: core/lesson_answer.py, core/offgrid_rules.py
from: commit:b16f0af7
---
In the cold storage sweep three questions (a root cellar's vents, mice, onions over winter) still got the gardening course's drying page after their routes were added, because lesson_answer.find runs earlier in the turn and its dry_store pattern takes any "root cellar". The fix is the lesson's NOT_ASKS entry, kept narrow: test_self_reliance_paths keeps the older lessons' own questions (plain "how do I store onions" stays the lesson's). When a probe shows "From the ... course" for a sweep question, exclude it there rather than adding a route.
