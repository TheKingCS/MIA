---
id: K-0886
kind: lesson
title: Barn rows: a short noun like 'pen' or 'water heater' reaches past the barn
status: confirmed
by: claude
created: 2026-12-15T09:46:04+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:b69167bbd1cc8509b3a60cb1d86b6f9a84b2c3fc
---
Sweep 64 added barn chore rows to animal_facts' SPRING_STOCK, which is read before the older poultry tables. A muddy-stall row that also named 'pen' and allowed no verb took sweep 50's 'the ducks made the pen muddy' (its test caught it), and a 'water heater' alternative would have answered a house water heater with stock tank advice. Both narrowed: stall, paddock, barn or lot with 'is' or 'are', and a waterer, trough, stock tank or chicken water heater. Early tables need the narrowest patterns.
