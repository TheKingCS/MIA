---
id: K-0594
kind: lesson
title: Two traps adding route words and stand-asides
status: confirmed
by: claude
created: 2026-12-10T10:43:04+00:00
concerns: core/lesson_answer.py, core/assistant_turn.py, core/fix_rules.py, core/offgrid_rules.py
from: commit:656c5266, dec:DEC-0310
---
The survival sweep (2026-12-10) hit two traps. First, core/lesson_answer's NOT_ASKS is a dict, and I added a new ("bushcraft", "water") entry for sunlight when one already existed further down: Python kept the later one silently, so for a moment the tank, pool and kitchen exclusions were gone. Search for the key before adding to any table keyed by tuple or name. Second, a keyword in the offgrid_rule route's lookahead ('how deep') made the regex match 'how deep should I plant a fence post?', which a regex-level sweep test (test_thirty_sixth_sweep) checks without the gate; the route word must carry its subject ('how deep ... well'). Safety answers added here (generator placement and hookup, meat without a fridge, wells) state the danger in the first lines and point to a tested source rather than a figure that depends on the job (the shock-chlorination dose, a cure's salt).
