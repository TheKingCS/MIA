---
id: K-0702
kind: lesson
title: Tree sweep: a table checked first can shadow older rows that were never in the probe
status: confirmed
by: claude
created: 2026-12-12T05:58:31+00:00
concerns: core/land_rules.py
from: commit:365381a6
---
TREES in land_rules is checked before RULES and LAWN; my planting-time and watering rows shadowed older lawn-sweep and orchard-sweep rows, which only the older sweep tests caught. Grep the module for the topic before adding a row to a first-checked table, and run every sweep test, not only the new one.
