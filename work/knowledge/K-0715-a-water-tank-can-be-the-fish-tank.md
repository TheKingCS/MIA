---
id: K-0715
kind: lesson
title: A water tank can be the fish tank
status: confirmed
by: claude
created: 2026-12-12T11:05:54+00:00
concerns: core/offgrid_rules.py, tests/test_sanitation_sweep.py, tests/test_water_sweep.py
from: commit:115ad523
---
The sanitation sweep added a bleach answer for cleaning a water tank; the water sweep test and the code-routes corpus caught it, since "the water tank" can be the aquaponics tank, where bleach kills the fish. The row and route came out. Grep the tests for a question before answering it with chemicals.
