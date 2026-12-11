---
id: K-0654
kind: lesson
title: Kitchen sweep three: respect what earlier sweeps kept out
status: confirmed
by: claude
created: 2026-12-11T11:07:20+00:00
concerns: core/kitchen_making.py, core/assistant_turn.py
from: commit:d8a00d35
---
Twelve kitchen_making rows and a strict route. What went wrong: rows for leftovers' days and Instant Pot rice broke the hundred-and-eighth sweep's test, which keeps exactly those out of kitchen_making; both were taken out again rather than changing that test. A broad buttermilk row answered "how do I make buttermilk biscuits" (a recipe, the model's, per the sixty-eighth sweep); the row now needs buttermilk to end the sentence. Plain recipes are left to the model on purpose; computer and phone help has no table at all, a new tool for Zac to decide.
