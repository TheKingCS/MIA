---
id: K-0825
kind: lesson
title: Calling a rule function directly finds most of a statement sweep's answers
status: confirmed
by: claude
created: 2026-12-14T03:32:20+00:00
concerns: core/assistant_turn.py, core/animal_facts.py, tests/test_bee_sweep_five.py
from: commit:0c481172
---
In a seventh mixed sweep (2026-12-14), 24 of 30 problems said as statements went to the model, but calling every rule function directly on each miss (scratch cand6.py: house_fix, making_food, say, grow_rule, land_rule, offgrid_rule, garden_trouble.trouble and the rest) showed 11 already had a fitting answer: only the route was missing. Read each hit before routing to it, though: say() gives a gestation answer for 'my horse is limping' and 'my rabbit isn't eating', which only a new or widened row fixes. A test asking 'which animal?' for a question with no answer of its own is a placeholder: when the answer arrives, keep the test's intent (here, never varroa's answer for hens) and change what it expects.
