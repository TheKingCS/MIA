---
id: K-0923
kind: lesson
title: Rabbit breeding words are shared with goats
status: confirmed
by: claude
created: 2026-12-16T04:20:13+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:cb307d731e8e8bd176c954c0bbd9170c5f265df9
---
Sweep 101 routed 22 rabbit statements to animal_facts. Buck, doe and kid name both rabbits' and goats' animals, so a breeding row that matched a bare 'the buck won't breed the doe' gave a goat keeper rabbit advice; the buck and doe rows now need the word rabbit, and a test holds that. Ten of the misses already had answers whose patterns only took the question form (snuffles, head tilt, ear mites, stasis, sore hocks): widening those beat writing duplicates.
