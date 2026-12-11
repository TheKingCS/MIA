---
id: K-0639
kind: lesson
title: Vehicle sweep two: an older keep-away can be a placeholder for a missing answer
status: confirmed
by: claude
created: 2026-12-11T05:40:01+00:00
concerns: core/truck_facts.py, core/assistant_turn.py
from: commit:61370770
---
25 of 40 vehicle questions went to the model; core/truck_facts.TRUCK_HOW answers them before RULES, with a strict truck_rule route. Old RULES' tire change matched 'put on tire chains', so new rows go in their own table checked first and must be narrow. The general shaking row needed a lookahead so 'shake when I brake' reaches its own row. tests/test_seventieth_sweep kept 'why won't my car start?' off every route only so the generator's fix_rule wouldn't answer it; with a real car answer it now routes to truck_rule. A bare 'change my air filter' is left to the model, since it may be the furnace's.
