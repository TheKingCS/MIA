---
id: K-0774
kind: lesson
title: A new laundry row can take an older laundry answer
status: confirmed
by: claude
created: 2026-12-13T07:34:10+00:00
concerns: core/house_fixes.py, core/assistant_turn.py
from: commit:e372aa58
---
The second laundry sweep (LAUNDRY_TWO in core/house_fixes.py) sits before the cleaning rows, so a wide row there wins over the first sweep. A "whiten" alternative in the whites row took "whiten white clothes without bleach" from the older whitening row; the first sweep test caught it and the row was narrowed to keeping whites white. Hat, hand-wash and cold-water rows also needed look-aheads so a gas cap, a car, dishes and chicken stay out. Deodorant marks had gone to craft_rule and got a recipe for making deodorant; a house row now answers the marks first.
