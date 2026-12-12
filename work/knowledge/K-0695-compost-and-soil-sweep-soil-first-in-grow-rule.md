---
id: K-0695
kind: lesson
title: Compost and soil sweep: SOIL first in grow_rule
status: confirmed
by: claude
created: 2026-12-12T03:02:53+00:00
concerns: core/crop_growing.py, core/assistant_turn.py
from: commit:3e697a1d
---
core/crop_growing.py SOIL is checked before INDOOR_HOW and GARDEN_HOW. N-P-K lives in crop_growing (not land_rules) and wood ash in land_rules, so their routes go to grow_rule and land_rule respectively; check which module holds an answer with grep before routing.
