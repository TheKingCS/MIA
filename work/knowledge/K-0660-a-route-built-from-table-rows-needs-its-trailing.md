---
id: K-0660
kind: lesson
title: A route built from table rows needs its trailing words optional
status: confirmed
by: claude
created: 2026-12-11T14:12:19+00:00
concerns: core/crop_growing.py, core/assistant_turn.py
from: commit:2eaa65f9
---
Forty houseplant and indoor growing questions went through whole turns; 30 went to the model. crop_growing gained INDOOR_HOW, checked first, and the grow_rule route was built from those rows wrapped in a whole-sentence anchor. Three still missed: a row ending in a literal space before an optional group ("use (?:for )?") needs that space inside the group, and a row that stops before the sentence does ("... houseplant" then "need", "brown tips" then "on my plant leaves") needs the tail made optional in the route. Probe again after building a route this way.
