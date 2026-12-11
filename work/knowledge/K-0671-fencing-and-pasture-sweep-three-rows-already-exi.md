---
id: K-0671
kind: lesson
title: Fencing and pasture sweep: three rows already existed further down
status: confirmed
by: claude
created: 2026-12-11T19:36:47+00:00
concerns: core/shop_facts.py, core/animal_facts.py, core/land_rules.py
from: commit:44b134fd
---
A sagging gate and a pig fence already had answers lower in their tables (A gate that won't sag; Fencing pigs: electric), and new first rows took them over; older sweep tests caught both. The fix was to drop the new rows and widen the old patterns (dragging gates, what fence for pigs). Fence questions about cattle, sheep and horses had fallen through animal_facts.say to a gestation answer, a wrong answer the model never saw.
