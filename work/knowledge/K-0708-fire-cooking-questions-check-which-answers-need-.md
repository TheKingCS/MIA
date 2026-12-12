---
id: K-0708
kind: lesson
title: Fire cooking questions: check which answers need carbon monoxide
status: confirmed
by: claude
created: 2026-12-12T08:22:48+00:00
concerns: core/kitchen_making.py, tests/test_fire_cooking_sweep.py
from: commit:7e08dfa5
---
A sweep adding FIRE to kitchen_making. Only charcoal, Dutch oven coals and smokehouse answers carry _CO; a haybox has no fire and needs none, and the wood cookstove names a CO alarm instead. Pick safety-test questions by what each answer actually needs, not by the table they share. Jerky over a fire and boiling water without a pot stay with their lessons, which run before routes.
