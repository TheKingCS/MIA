---
id: K-0742
kind: lesson
title: Wood finishing sweep: older sweeps own some of the same words
status: confirmed
by: claude
created: 2026-12-12T20:43:09+00:00
concerns: core/craft_rules.py, core/assistant_turn.py, core/lesson_answer.py
from: commit:7c8b8097
---
A finishing sweep sent 37 of 40 questions to the model. A FINISHING table in core/craft_rules answers them, checked first. The woodturning sweep already answered applying tung oil, tung vs linseed, linseed rags and applying wipe-on poly, and the new broad tung and linseed rows took them; look-aheads now leave those to it. Every drying-oil answer appends _RAGS, the fire warning, and a test checks it.
