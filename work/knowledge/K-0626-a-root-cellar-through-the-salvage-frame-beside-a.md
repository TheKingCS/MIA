---
id: K-0626
kind: implementation
title: A root cellar through the salvage frame, beside an older general answer
status: confirmed
by: claude
created: 2026-12-10T23:30:27+00:00
concerns: core/root_cellar.py, core/junk_pile.py, core/salvage_parts.py, core/offgrid_rules.py
from: commit:ef21f2f3
---
core/root_cellar.py follows core/solar_dryer.py's shape. core/offgrid_rules already answered 'how do I build a root cellar?' (tests/test_eightieth_sweep.py pins it), so rig_cellar returns None unless a container to bury is named, like rig_rocket with no part or tube. A part that fills two builds' roles (the 55-gallon drum fills the sand filter and the root cellar) changes junk_pile's ready order: tests/test_junk_pile.py expects the filter last among one-role builds, so the cellar sits before it in BUILDS. The old chest freezer is a danger_first part: a child shut inside suffocates, so its latch comes off before anything else.
