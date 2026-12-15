---
id: K-0869
kind: lesson
title: Sweep 47: fences, pasture, ponds and hay said as they are
status: confirmed
by: claude
created: 2026-12-15T02:29:11+00:00
concerns: core/land_rules.py, core/animal_facts.py, core/assistant_turn.py
from: commit:435b042dc78603b4686045be2818d7f9649d7902
---
Ten of 24 misses already had answers in land_rules, shop_facts or animal_facts. 'The goats keep escaping' had a route already, but _own_tool_for returned None because the animal_facts row only heard 'my' or 'our': a route is only taken when its tool answers, so widen the row, not the route. A new animal_care route for it broke the eighth sweep's test, which expects animal_facts' goat answer. Wet bales are watched for heat, never opened hot.
