---
id: K-0592
kind: lesson
title: A course's words are phrases, so a plain noun didn't find it
status: confirmed
by: claude
created: 2026-12-10T09:55:58+00:00
concerns: core/paths.py, core/salvage_wind_path.py, core/assistant_turn.py, core/improvise.py
from: commit:9f5193fc, dec:DEC-0310
---
paths.find_program matches a program's words as substrings of the sentence, and the windmill walkthrough only had phrases ('build a windmill', 'junkyard windmill'), so 'how far along am I with my windmill?' found no course and went to the model even after the route matched. Adding the plain nouns ('windmill', 'wind turbine') was safe because no other course uses them; check that before adding a plain noun to any course. The learning_progress gate also wanted a lesson word or the course's full name; a salvage build he started now counts by its own noun. In the same round, rig_wind's month figure was right but read as wrong: 26 W steady and 18 kWh a month, with 'half reaches the battery'. The gust factor (1.9) was in the sums but not in the sentence, so it is said now.
