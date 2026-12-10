---
id: K-0610
kind: method
title: Minor first aid answered in code, always ending with when it isn't minor
status: confirmed
by: claude
created: 2026-12-10T17:09:13+00:00
concerns: core/fix_rules.py, core/assistant_turn.py, tests/test_minor_first_aid_sweep.py
from: commit:ba0b8285
---
Sweep 2026-12-10: 17 fix_rules rows for everyday first aid (splinter, sting, cut, stitches, poison ivy, tick, sprain, nosebleed, blister, sunburn, infected cut, fish hook, smashed finger, pulled back, chapped hands, icing, tetanus) plus a narrow fix_rule route. Each row ends with when to get it seen; a test checks every row has an escalation line and no country's emergency number (use 'your emergency number'). The first_aid_floor still runs first, so anaphylaxis and bleeding that won't stop never reach these rows; the sweep test checks that. Lesson: the icing row first lacked an escalation line and the test caught it.
