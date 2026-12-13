---
id: K-0756
kind: lesson
title: A near answer is a wrong answer for wiring
status: confirmed
by: claude
created: 2026-12-13T01:57:02+00:00
concerns: core/house_fixes.py, core/shop_facts.py, core/offgrid_rules.py, core/assistant_turn.py
from: commit:a44e6db4
---
The electrical sweep found a three-way switch and a dimmer given single-pole wiring and a 240 V outlet given an ordinary outlet swap: close enough to sound right, wrong enough to be dangerous. Each now has its own row in house_fixes.WIRING, checked before ELECTRIC. house_fixes._NOT_HOUSE excludes barns, so a barn's wiring went to shop_facts.RULES.
