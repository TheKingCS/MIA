---
id: K-0803
kind: lesson
title: Household pest sweep: half the misses had answers already
status: confirmed
by: claude
created: 2026-12-13T17:28:01+00:00
concerns: core/house_fixes.py
from: commit:a47229bf
---
Bed bugs, mouse droppings, spiders, termites, wasps, bats and squirrels already had house_fixes rows; they only lacked a route. A row that names a pest by itself (rats) needs a lookahead to skip the flock feed questions animal_facts owns.
