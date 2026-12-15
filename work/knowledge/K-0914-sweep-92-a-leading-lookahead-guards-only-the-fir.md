---
id: K-0914
kind: lesson
title: Sweep 92: a leading lookahead guards only the first alternative
status: confirmed
by: claude
created: 2026-12-15T22:55:07+00:00
concerns: core/crop_growing.py, core/assistant_turn.py
from: commit:b5830d3c5edb5e524ab1448d515601cfc613b46c
---
Seed starting, corn and weed statements went to the model; new GARDEN_SEASON rows answer them. The nearby check caught 'the canned corn is bland' getting the sweet corn answer: the food-guard lookahead sat before 'a|b', so it only guarded 'a'. Wrap the alternatives in one group after the lookahead.
