---
id: K-0638
kind: lesson
title: Preparedness sweep: quiet the floor only for the whole planning sentence
status: confirmed
by: claude
created: 2026-12-11T05:14:51+00:00
concerns: core/offgrid_rules.py, core/first_aid_floor.py, core/assistant_turn.py
from: commit:1385f48c
---
16 of 40 preparedness questions went to the model; core/offgrid_rules.PREPARE answers them before RULES, with a strict offgrid_rule route. 'how do I prepare for a wildfire?' set off first_aid_floor's fire kind through the bare word 'wildfire'. The stand-aside in _FIGURE is anchored to the whole sentence (^...$), so 'how do I prepare for a wildfire, it is a mile away', 'wildfire!' and 'theres a wildfire coming toward us' still reach the floor; those join the never-misses list. The tornado row reuses storm_ready.TORNADO_NOW rather than a second copy of the shelter words. Answers name 'your emergency number', never 911.
