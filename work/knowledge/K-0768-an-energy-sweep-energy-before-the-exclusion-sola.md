---
id: K-0768
kind: lesson
title: An energy sweep: ENERGY before the exclusion, solar fenced to the house
status: confirmed
by: claude
created: 2026-12-13T05:16:45+00:00
concerns: core/house_fixes.py, core/assistant_turn.py
from: commit:3eebfa6b
---
Using less energy and water sent 25 of 40 questions to the model; finding air leaks got finding a water leak and are ceiling fans worth it got installing one. ENERGY in house_fixes runs before _NOT_HOUSE (which excludes the word solar), so its solar row has its own look-ahead keeping a greenhouse, barn, shed, camper or pump on offgrid_rules. No currency sign in any row: the money is said as percentages.
