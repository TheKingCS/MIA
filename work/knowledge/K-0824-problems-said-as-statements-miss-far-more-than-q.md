---
id: K-0824
kind: lesson
title: Problems said as statements miss far more than questions do
status: confirmed
by: claude
created: 2026-12-14T03:02:20+00:00
concerns: core/garden_trouble.py, core/equipment_rules.py, core/assistant_turn.py
from: commit:583d33de
---
A sixth mixed sweep (2026-12-14) put 30 homestead problems as statements ('my jam didn't set', 'my goat isn't eating'): 22 went to the model, against about 5 in 30 for 'how do I' questions. Ten already had answers that only needed a route; several older rows only heard 'how do I stop...' or 'why are...' forms, and garden_trouble needed its _ASK to take 'my ...' as asking. Two traps again: a leading lookahead must sit at the start (a trailing (?!...white smoke) after smok\w* never fires on 'white smoke'), and grep for an older row before writing one (the loose hammer-head row already covered an axe).
