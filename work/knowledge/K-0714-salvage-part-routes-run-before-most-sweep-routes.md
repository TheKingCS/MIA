---
id: K-0714
kind: lesson
title: Salvage part routes run before most sweep routes
status: confirmed
by: claude
created: 2026-12-12T10:40:41+00:00
concerns: core/crop_growing.py, core/assistant_turn.py, tests/test_greenhouse_season_sweep.py
from: commit:0b6f5d7d
---
In the greenhouse sweep, "build a greenhouse from old windows" went to salvage_part (a sliding glass door panel), because the salvage routes sit earlier in _OWN_ROUTES than the newer sweep routes. A whole build made of salvage needs its own narrow route placed ahead of the salvage ones. Also: a new greenhouse snow row shadowed the weather sweep row; narrowed to hoop houses.
