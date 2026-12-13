---
id: K-0767
kind: lesson
title: A driving sweep: DRIVING first in truck_facts, the won't-start row kept narrow
status: confirmed
by: claude
created: 2026-12-13T05:11:45+00:00
concerns: core/truck_facts.py, core/assistant_turn.py
from: commit:742b59a4
---
Driving and roadside questions sent 16 of 40 to the model. DRIVING in truck_facts is checked first. A broad won't-start row stole my car clicks but won't start from the vehicle sweeps (their answer says clicking but not cranking): it now takes only how do I fix a car that won't start. The accident answer says call your emergency number, never one country's; driving through moving water says turn around.
