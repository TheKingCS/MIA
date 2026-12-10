---
id: K-0625
kind: implementation
title: The solar food dryer's walkthrough
status: confirmed
by: claude
created: 2026-12-10T22:43:57+00:00
concerns: core/salvage_dryer_path.py, core/paths.py, core/self_reliance.py, core/junk_pile.py
from: commit:88cf8788
---
core/salvage_dryer_path.py follows core/salvage_rocket_path.py: a Program of four Stages registered with core.paths.register, imported in paths._builtins(), listed in core/self_reliance's power area, and named as junk_pile's teach words. Its one counted check is the box's hottest °F on a clear day (passes at 95, the bottom of drying's 95 to 145°F); the rest are said. Its lessons repeat core/solar_dryer.py's numbers and stops word for word so tests can check they agree. Add each new walkthrough's teach-me phrasing to tests/test_salvage_hydro_path.py's whole-turn list.
