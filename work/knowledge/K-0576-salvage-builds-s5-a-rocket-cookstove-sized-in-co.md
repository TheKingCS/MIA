---
id: K-0576
kind: implementation
title: Salvage builds S5: a rocket cookstove sized in code
status: confirmed
by: claude
created: 2026-12-10T05:03:51+00:00
concerns: core/rocket_stove.py, core/salvage_parts.py, core/assistant_turn.py
from: commit:8c444a10, dec:DEC-0310
---
core/rocket_stove.sizes: one tube size throughout, tunnel 2x the tube, riser 2x the tunnel, feed tube as the tunnel, a quarter-tube gap under the pot; wood_for_boil: a gallon 60->212F is 1,268 BTU, dry wood 8,000 BTU/lb, 30% into the pot (10% for an open fire). New parts carry extras['stove'] (tube, chamber, body, never_inside). What went wrong: the '#?10 cans' name caught '10 cans of beans', so it needs '#' or 'number'; and the eightieth sweep expects a bare 'how do I build a rocket stove?' to reach offgrid_rule, so rig_rocket answers only when a stove part or a tube size is named.
