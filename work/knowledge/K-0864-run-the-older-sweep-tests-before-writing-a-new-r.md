---
id: K-0864
kind: lesson
title: Run the older sweep tests before writing a new row, not after
status: confirmed
by: claude
created: 2026-12-15T00:32:48+00:00
concerns: core/land_rules.py, core/garden_trouble.py, core/assistant_turn.py
from: commit:2c427a6a
---
A forty-second mixed sweep added three orchard rows (chewed bark, a leaning young tree, spots on apples) that duplicated older land_rules rows, though an earlier lesson that day said to grep first. Older sweep tests caught all three. Cheaper: before writing rows, run each missed sentence's key noun through grep -n on the module and read the matching rows' answers; widen one that fits. The older leaning row gained the arborist line for a tree whose soil heaves at its base.
