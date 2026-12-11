---
id: K-0670
kind: lesson
title: Well and septic sweep: an exclusion list can hide a whole topic
status: confirmed
by: claude
created: 2026-12-11T19:10:45+00:00
concerns: core/house_fixes.py, core/water_system.py
from: commit:d6e3dc62
---
house_fix drops any question naming a septic field (_NOT_HOUSE), so new septic rows in RULES never answered; they went in a SEPTIC table checked before the exclusion, like CLEANING. Two old rows were answering the wrong question (low pressure got the switch settings, a buried leak got pipe sizes): a negative lookahead fixed each. A new cistern row first took cleaning from offgrid_rules, whose answer was already good; test_water_sweep caught it.
