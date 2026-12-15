---
id: K-0895
kind: lesson
title: Kitchen statements were mostly answered already; 'soggy' needs a cooking context
status: confirmed
by: claude
created: 2026-12-15T13:52:47+00:00
concerns: core/kitchen_making.py, core/assistant_turn.py
from: commit:16596e7b430e721d97bf2ff6a193fda556493097
---
Sweep 73 found 22 of 30 kitchen mishaps already reached kitchen_making, the best-covered area so far. The new soggy-vegetables row first answered 'the carrots are soggy in the fridge' with cooking advice; it now skips the fridge, crisper, freezer, storage, cellar and garden.
