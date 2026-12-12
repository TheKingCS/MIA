---
id: K-0730
kind: lesson
title: Seasonal questions: a named month or season is a group of the same regex, and planting has its own c
status: confirmed
by: claude
created: 2026-12-12T17:19:28+00:00
concerns: core/assistant_turn.py, core/planting_now.py, core/animal_facts.py, core/crop_growing.py, core/offgrid_rules.py
from: commit:98f7671b
---
The seasonal sweep found that month and season chores phrased new ways ("what garden chores are there in December", "what should I do to get ready for spring", "what fall chores does a homestead have") went to the model. They were added as new named groups (month3, season3, season4) of _HOMESTEAD_MONTH and read in the handler, rather than as a new route, so the before-a-season logic stays in one place. "What should I plant in <month>" is not the homestead year: it is the frost calendar (planting_now.say_next_month with a month), and from July to October it is the fall garden (say_fall), since the spring calendar has nothing then. Ordering seeds is dated from the first indoor start, never a fixed month.
