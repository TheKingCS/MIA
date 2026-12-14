---
id: K-0850
kind: lesson
title: A 'which animal?' answer means the tables have no row, not that the animal is unknown
status: confirmed
by: claude
created: 2026-12-14T18:28:51+00:00
concerns: core/animal_facts.py
from: commit:71d489c7
---
Sweep twenty-eight: animal_facts.say answered 21 everyday bee troubles 'Which animal? I have goat, sheep...', because bees aren't in GESTATION and no bee row heard the words; the turn sent those to the model. Bee rows go in BEES_FOUR (checked first by bee_answer). Patterns that name bees, hive or colony keep other animals out: 'the goats are aggressive' and 'the house is full of ants' stay the model's, pinned in the sweep's NEARBY.
