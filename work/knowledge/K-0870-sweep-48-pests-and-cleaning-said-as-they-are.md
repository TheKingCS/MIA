---
id: K-0870
kind: lesson
title: Sweep 48: pests and cleaning said as they are
status: confirmed
by: claude
created: 2026-12-15T03:01:31+00:00
concerns: core/house_fixes.py, core/animal_facts.py, core/assistant_turn.py
from: commit:00c46040e6816c38f60b1df08b01c25d0db9227a
---
15 of 22 misses already had answers. I wrote new rows for rats in the barn and a dirty oven before grepping animal_care and the older CLEANING table, and older tests caught both: animal_care has a barn and coop rodent answer, and CLEANING has 'Cleaning an oven'. Grep every module that might hold the noun, not only the one the probe pointed at. house_fixes drops anything naming a barn, coop or oven (_NOT_HOUSE) before its RULES tables, so a barn sentence never reaches the old mice row. 'There's' needs its own spelling in a route ('s with no space).
