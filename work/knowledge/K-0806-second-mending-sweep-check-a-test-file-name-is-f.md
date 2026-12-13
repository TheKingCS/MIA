---
id: K-0806
kind: lesson
title: Second mending sweep: check a test file name is free before writing it
status: confirmed
by: claude
created: 2026-12-13T18:53:16+00:00
concerns: core/craft_rules.py, tests/test_mending_sweep.py
from: commit:47738e02
---
The new sweep test was first written over tests/test_mending_sweep.py, which an earlier sweep owns: the ls check printed the path but went unread. Restored from git and saved as test_mending_sweep_two.py. Also: a broad tent repair row took the older tent hole question, and a by-hand stitch row and a jeans thread row took leather and denim-needle questions; a lookahead at the start keeps each older answer.
