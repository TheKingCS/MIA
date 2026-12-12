---
id: K-0748
kind: lesson
title: Cutting board sweep: the lesson took oiling, not finishing
status: confirmed
by: claude
created: 2026-12-12T22:42:43+00:00
concerns: core/craft_rules.py, core/lesson_answer.py, core/assistant_turn.py
from: commit:02340a1d
---
A cutting board sweep sent 32 of 40 questions to the model, and "how do I oil a cutting board?" got the bench course step on Danish and linseed oil. The finishes lesson excludes oiling a cutting board now (mineral oil is its own row), while "finish a cutting board" stays the lesson, which test_hobby_lessons expects. Flattening end grain says never a planer: a safety line, tested.
