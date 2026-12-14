---
id: K-0843
kind: lesson
title: Search the rule tables' answers before writing a new row
status: confirmed
by: claude
created: 2026-12-14T15:16:24+00:00
concerns: core/offgrid_rules.py
from: commit:50ab4259
---
Sweep twenty-one: a new 'solar batteries dying fast' row in offgrid COLD came before the seventh sweep's WINTER row ('Solar batteries flat by morning') and took 'my solar batteries die overnight' from it; the run caught it. Grep the core/*_rules.py answers for the subject (here 'Solar batteries') before adding a row, and widen the one there. A broad battery row also caught a phone's and a truck's battery: say which batteries. 'The power is out' is left to the model on purpose: its outage tool starts the outage clock.
