---
id: K-0899
kind: lesson
title: Compost and soil sweep: a statement row can take a question; grep the tests too
status: confirmed
by: claude
created: 2026-12-15T15:54:43+00:00
concerns: core/crop_growing.py, core/land_rules.py, core/garden_trouble.py, core/assistant_turn.py
from: commit:da0f5c41b49ac519887bc16d5a752a8ccc5fea0a
---
Sweep 77 added a 'soil low in nitrogen' row whose alternative '(soil|garden) ... needs nitrogen' also took the older question 'how do I know if my soil needs nitrogen?' from test_compost_soil_sweep_two, which wanted its own answer. A row written for a statement should use statement verbs ('is low in', 'lacks') not ones a question shares ('needs'). Before writing rows, grep tests/ for the noun as well as core/. Two more overreaches were narrowed after calling the tools on nearby sentences: mushrooms in wood chips (kept off growing them) and missing earthworms (kept off a bare 'the worms are gone'). garden_trouble's _ASK gate now takes 'the soil' and 'the dirt'.
