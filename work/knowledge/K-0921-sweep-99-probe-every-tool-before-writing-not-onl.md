---
id: K-0921
kind: lesson
title: Sweep 99: probe every tool before writing, not only the likely one
status: confirmed
by: claude
created: 2026-12-16T03:14:06+00:00
concerns: core/craft_rules.py, core/assistant_turn.py
from: commit:f88a164546e5a4e4071ff4032bd1cf8e2c7425b8
---
Chainsaw statements went to the model; new CHAINSAW rows in core/craft_rules.py answer them. I checked craft_rule and equipment_rule only on the bare sentences, so a new chain tension row and route took 'the chainsaw chain keeps coming off' from equipment_rule's older answer, and three earlier tests caught it; a kickback row with plain 'saw' took a table saw's kickback. Run each candidate tool on the final sentences before writing rows, and tie saw rows to 'chainsaw'.
