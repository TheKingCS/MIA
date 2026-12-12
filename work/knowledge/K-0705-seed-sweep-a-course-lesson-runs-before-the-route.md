---
id: K-0705
kind: lesson
title: Seed sweep: a course lesson runs before the routes
status: confirmed
by: claude
created: 2026-12-12T07:11:27+00:00
concerns: core/making_facts.py, core/lesson_answer.py
from: commit:51dfa408
---
In a whole turn _lesson_reply comes before _own_tool_for, so "how do I start a seed library" got the seed-starting lesson whatever the route said. The fix is core/lesson_answer NOT_ASKS for that lesson. Also, a word like grain in a new route took threshing grain from the field crop sweep; older sweep tests caught it.
