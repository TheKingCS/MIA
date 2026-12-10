---
id: K-0612
kind: test-procedure
title: Probe everyday sentences with emergency words against the floor both ways
status: confirmed
by: claude
created: 2026-12-10T17:52:53+00:00
concerns: core/first_aid_floor.py, tests/test_first_aid_floor_never_misses.py
from: commit:df42b094
---
2026-12-10: after a false alarm (lighting a wood stove), a probe of 26 everyday sentences using fire, smoke, gas and bleed words found no other false alarms that mattered, but two real dangers that had gone quiet: a vehicle smoking from under the hood and a burning smell from an appliance, wiring or a car. Both now caught and on tests/test_first_aid_floor_never_misses.py. Gas-leak and CO-detector questions do get the floor's steps; left alone, since narrowing them risks missing 'I think I smell gas, what does it smell like'.
