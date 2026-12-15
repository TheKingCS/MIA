---
id: K-0862
kind: lesson
title: Small engine routes: never route a bare 'the engine', and widen the old tractor battery row
status: confirmed
by: claude
created: 2026-12-15T00:15:56+00:00
concerns: core/equipment_rules.py, core/assistant_turn.py
from: commit:5a1dafc3
---
A fortieth mixed sweep routed small engine troubles to equipment_rule. 'The engine is running rough' could be a car's, so only 'the small engine' and named machines are routed; the rows themselves exclude car, truck, van and diesel. A new dead tractor battery row duplicated a shop sweep's row (named in the module docstring): it was removed and the older row widened. Read the module docstring's list before adding a row. A smoking mower or tractor and a carburetor leaking gas still get the fire and gas floor's answer; that is Zac's call.
