---
id: K-0623
kind: test-procedure
title: Check the emergency floor the other way: every everyday sweep's sentences
status: confirmed
by: claude
created: 2026-12-10T22:00:20+00:00
concerns: core/first_aid_floor.py, tests/test_everyday_emergencies_sweep.py
from: commit:b1c0ffca
---
After widening the floor, run every string constant from tests/test_*sweep*.py (not the emergency sweeps themselves) through first_aid_floor.kinds() with ast; 6,420 sentences gave 27 alarms on 2026-12-10, mostly real fires those sweeps meant. Read each: the false ones were a lit wood stove said as done or asked whether to, and a ppm reading of curing salt or a fish tank. Quiet a false one with a carve-out or a lookahead and pin the real neighbours (smoke everywhere after lighting the stove; a CO detector's ppm) in the never-misses list. Also put each new round through whole turns with tools.turn_probe.
