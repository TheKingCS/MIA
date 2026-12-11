---
id: K-0668
kind: lesson
title: Bee sweep two: check the older answer before a new row
status: confirmed
by: claude
created: 2026-12-11T18:00:13+00:00
concerns: core/animal_facts.py
from: commit:73f3a6e1
---
A new BEES_HOW winterizing row shadowed BEES_WINTER, which already answered it; test_fifty_sixth_sweep caught it and the row was removed. Before adding a row to a care table, call say() on the question and keep an existing answer.
