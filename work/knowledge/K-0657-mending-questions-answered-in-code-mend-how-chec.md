---
id: K-0657
kind: lesson
title: Mending questions answered in code: MEND_HOW checked first
status: confirmed
by: claude
created: 2026-12-11T13:01:50+00:00
concerns: core/craft_rules.py, core/assistant_turn.py, tests/test_seventy_sixth_sweep.py
from: commit:bfbb9b04
---
Forty mending and homemade-goods questions went through whole turns; 31 went to the model. craft_rules gained MEND_HOW, checked before WOOD_HOW and RULES so its narrower rows win, and a strict craft_rule route. Lye soap says goggles, gloves and never water into lye first. An older sweep asserted a hole in jeans routes nowhere (it was guarding against a house fix); the check now says what its description meant: never house_fix, and craft_rule answers it.
