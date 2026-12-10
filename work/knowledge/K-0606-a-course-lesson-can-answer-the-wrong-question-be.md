---
id: K-0606
kind: lesson
title: A course lesson can answer the wrong question before any tool route
status: confirmed
by: claude
created: 2026-12-10T15:12:29+00:00
concerns: core/lesson_answer.py, core/kitchen_making.py
from: commit:4e531470
---
Course lessons (core/lesson_answer, via _own_tool_reply) run before the _OWN_TOOLS routes, so a broad lesson pattern can take a question a tool answers better: the pressure canner lesson answered "how do I know if canned food is bad" with venting the canner. A route alone doesn't fix that; the lesson's NOT_ASKS (here _NotTheCanner and _CANNING_OWN) must stand it aside. Sweeps should read the whole reply, not only whether it came from code.
