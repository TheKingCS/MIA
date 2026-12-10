---
id: K-0605
kind: lesson
title: A new route into animal_facts can fall through to an unrelated fact
status: confirmed
by: claude
created: 2026-12-10T14:50:33+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:6cbe76f3
---
The can-it-eat route sent "can I feed my pigs corn" (a food not in the table) on into animal_facts.say, which answered with a pig's gestation, because say() returns its first fact for any animal named. A route into a multi-fact module needs a stop for its own shape: _FOOD_ASKED returns the "Which animal?" text the gate skips on, so unknown foods reach the model. Also: writing regex source through a Python heredoc turned an unescaped \b into a backspace character; grep for $'\b' after such edits.
