---
id: K-0821
kind: lesson
title: Check an older row exists before adding a general one: stains and fridge coils
status: confirmed
by: claude
created: 2026-12-14T01:34:09+00:00
concerns: core/house_fixes.py, tests/test_mixed_day_sweep_three.py
from: commit:f8fd79b8
---
In a third mixed sweep, a general stains-on-work-clothes row and a fridge coils row took five questions from older laundry and appliance sweeps (grease, sweat and rust stains; refrigerator coils), caught by the run-all. The coils row was dropped and the older one widened to hear the coils on my fridge (the general fridge cleaning row had been answering it); the stains row now only takes plain stains on work clothes with no kind named. Before writing a row, probe the candidate tables with a few neighbor wordings, not only the miss itself.
