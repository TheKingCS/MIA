---
id: K-0651
kind: lesson
title: Putting-by sweep: a route needs its table to hear the same words
status: confirmed
by: claude
created: 2026-12-11T09:53:23+00:00
concerns: core/kitchen_making.py, core/canning_times.py, core/assistant_turn.py
from: commit:5a6f976e
---
Nine rows went at the top of kitchen_making.RULES with a strict making_food route, and two canning_time phrasings were added. What went wrong: routing "what altitude adjustment do I need for canning" to canning_time wasn't enough, since canning_times.say only gives the general altitude rule when ALTITUDE_ASK matches, and otherwise says it only has tested foods; the sweep test caught it and ALTITUDE_ASK got the phrasing too. Salsa and relish to can answer with the tested-recipe rule, never a recipe of our own.
