---
id: K-0891
kind: lesson
title: Fence sentences: a general 'fencing for X' row is not an answer to a trouble
status: confirmed
by: claude
created: 2026-12-15T11:50:18+00:00
concerns: core/land_rules.py, core/shop_facts.py, core/assistant_turn.py
from: commit:e34872aed65afdb0b6880b485ff230717058c075
---
Sweep 69 found 'the horses are chewing the fence' and 'the cattle are leaning on the fence' answered by animal_facts' 'Fencing for horses/cattle' rows (what fence to build), and 'the gate hinge broke' by the gate latch row; each got its own row in land_rules' SPRING_LAND and a route there. The broken-rails row first took 'the train rails are broken'; it now needs a fence word.
