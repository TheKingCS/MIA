---
id: K-0689
kind: lesson
title: Dairy sweep: milk in the kitchen table, the udder in the herd table
status: confirmed
by: claude
created: 2026-12-12T01:58:26+00:00
concerns: core/kitchen_making.py, core/animal_facts.py, core/assistant_turn.py
from: commit:cf7bea09
---
Milk handling and cheese went to core/kitchen_making.py DAIRY (after MEAT, before RULES); udder care went to core/animal_facts.py STOCK. The California Mastitis Test row has to sit before the general what-is-mastitis row, which would otherwise catch it. Buttermilk stays with kitchen_swap and milk yields with livestock_yield.
