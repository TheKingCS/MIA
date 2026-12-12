---
id: K-0735
kind: lesson
title: A word with other meanings needs a narrow row even inside a craft table
status: confirmed
by: claude
created: 2026-12-12T18:50:40+00:00
concerns: core/craft_rules.py
from: commit:b5c59c6b
---
The joinery sweep first wrote rows on bare words (biscuit, domino, drawers, table). craft_rule is reached only through routes, but several routes send broad wordings there, and a first-checked bare-word row would answer "how do I make biscuits" with a biscuit joiner or a live-edge table with a dining table. The rows now need the woodworking sense (biscuit joiner, Domino joiner, make or build drawers), and the table row starts with a negative look-ahead for live-edge, picnic, potting, saw and router. test_woodturning_sweep caught the live-edge table.
