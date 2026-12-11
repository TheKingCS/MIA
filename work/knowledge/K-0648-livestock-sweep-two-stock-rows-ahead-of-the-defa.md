---
id: K-0648
kind: lesson
title: Livestock sweep two: STOCK rows ahead of the default gestation
status: confirmed
by: claude
created: 2026-12-11T08:48:00+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:f607d343
---
animal_facts.say falls back to the named animal's gestation, so any goat, cow or horse question that reaches it without its own row gets "A goat carries about 150 days". Fourteen herd questions got STOCK rows (checked before that fallback) and one strict animal_facts route. When adding an animal_facts route, check say() for the sentence first: a route to a table that answers wrongly is worse than the model.
