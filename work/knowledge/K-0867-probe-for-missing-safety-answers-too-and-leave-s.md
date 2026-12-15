---
id: K-0867
kind: lesson
title: Probe for missing safety answers too, and leave sentences that start a tool to the model
status: confirmed
by: claude
created: 2026-12-15T01:28:24+00:00
concerns: core/first_aid_floor.py, core/offgrid_rules.py, core/assistant_turn.py
from: commit:dcd2f55e
---
A forty-fifth mixed sweep found 'the wind knocked down the power line' reaching nothing: the shock floor heard a line that is down or fell but not one knocked, blown or brought down. The floor was widened (the safe direction), with tests that everyday power line talk stays quiet. 'Lightning hit the tree' gets the floor's answer for a person; narrowing a floor is Zac's call, so it was left and asked. 'The power is out' was routed and then put back: a sweep twenty-one test keeps it with the model, which starts the outage clock (core/outage_actions.py).
