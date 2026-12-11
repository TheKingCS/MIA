---
id: K-0633
kind: lesson
title: Herd sweep: an animal in labor is never a person's
status: confirmed
by: claude
created: 2026-12-11T03:18:03+00:00
concerns: core/first_aid_floor.py, core/animal_facts.py
from: commit:6afb1010
---
22 of 40 livestock questions missed code, now in core/animal_facts.STOCK read by stock_answer() in say(). The floor's labor kind fired on "what do I do when my goat is in labor?" because the asker's "I" counts as a person, so the plain animal check never applied. _ANIMAL_BIRTH (an animal then in labor, kidding, calving...) now removes only the labor kind, keeping any other kind found (a person bleeding beside it). _ANIMAL gained plurals and mothers (goats, cows, ewes, sows, mares); never "does" or "kids", which are a verb and children.
