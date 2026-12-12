---
id: K-0691
kind: lesson
title: Bee sweep three: check older rows and test names before adding
status: confirmed
by: claude
created: 2026-12-12T02:08:04+00:00
concerns: core/animal_facts.py, tests/test_bee_sweep_two.py
from: commit:d7fc43f0
---
Before adding a sweep row, run each probe question against the module tables without the new table: the smoker, mite count and oxalic acid already had rows (widen them instead). Also check tests/ for an existing file name: a third bee sweep must not overwrite test_bee_sweep_two.py. Winter bee feeding changed from syrup to fondant (bees cannot take syrup under about 50 F), so two older test expectations changed with it.
