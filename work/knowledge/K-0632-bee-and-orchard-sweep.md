---
id: K-0632
kind: lesson
title: Bee and orchard sweep
status: confirmed
by: claude
created: 2026-12-11T02:56:59+00:00
concerns: core/animal_facts.py, core/land_rules.py, core/assistant_turn.py
from: commit:d13dc73e
---
30 of 40 missed code; bees were nearly bare (19 of 20). Bees went into core/animal_facts as a BEES table read by bee_answer() early in say(), standing aside for any swarm word so BEES_SWARM keeps it; the honey-for-winter row reuses BEES_WINTER. say() had answered every unmatched bee question with "Which animal?", which the new route would have exposed, so the test checks no answer starts that way. Orchard rows went at the end of core/land_rules.RULES. Cider rows exclude vinegar (making_food has it).
