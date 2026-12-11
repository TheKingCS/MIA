---
id: K-0681
kind: lesson
title: A lawn table beside the pasture rows keeps them apart by a lookahead
status: confirmed
by: claude
created: 2026-12-11T23:12:25+00:00
concerns: core/land_rules.py
from: commit:e7950665
---
Lawn and yard sweep: land_rules gained LAWN, checked before RULES, with a shared _NOT_PASTURE lookahead (pasture, hayfield, paddock, field, garden bed, crops) on the mowing, feeding and watering rows so a pasture keeps its own answer, and the tree-planting row skips fruit trees (the orchard rows answer those).
