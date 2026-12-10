---
id: K-0584
kind: implementation
title: The rocket stove walkthrough ties its numbers to rocket_stove.sizes
status: confirmed
by: claude
created: 2026-12-10T07:21:32+00:00
concerns: core/salvage_rocket_path.py, core/rocket_stove.py
from: commit:9f642550, dec:DEC-0310
---
core/salvage_rocket_path.py is the fourth salvage walkthrough (after water, wind and the sand filter). Its lesson text states the 4 in tube's tunnel (8 in), riser (16 in) and gap (1 in) and 'about half a pound' of wood a gallon; tests/test_salvage_rocket_path.py checks those against rocket_stove.sizes and wood_for_boil, so changing the sums fails the test until the lessons change too. Its words ('rocket stove', 'tin can stove') only feed paths.find_program; the voice routes for 'how do I build a rocket stove' (offgrid_rule) and rig_rocket are unchanged, checked by the sweeps.
