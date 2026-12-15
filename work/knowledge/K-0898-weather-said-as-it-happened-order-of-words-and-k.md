---
id: K-0898
kind: lesson
title: Weather said as it happened: order of words, and kin rows for the cause
status: confirmed
by: claude
created: 2026-12-15T15:26:44+00:00
concerns: core/crop_growing.py, core/land_rules.py, core/offgrid_rules.py, core/animal_care.py, core/equipment_rules.py, core/home_trouble.py, core/home_urgent.py, core/assistant_turn.py
from: commit:29a4346e9419b1cd0246c7be9ff336f45ea37a6f
---
Sweep 76 (weather) found most misses were rows that existed but heard only one word order: 'the pipes froze' but not 'the cold snap froze the pipes', 'the greenhouse blew over' but not 'the wind blew the greenhouse over', 'the power is out' but not 'out from the storm'. Before writing a new row, try the sentence's mirror order against the old one. Two new rows overreached and were narrowed by calling the tools directly on nearby sentences: corn 'knocked down' also took raccoons (now only by wind, storm, rain or hail), and 'air quality is bad' took a dusty shop (now needs smoke or wildfire). The frozen pipe floors were widened (widening a floor is allowed; narrowing is Zac's call). 'The smoke alarm is beeping' gets the house fire floor: reported, not changed.
