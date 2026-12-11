---
id: K-0640
kind: lesson
title: Cleaning sweep two: a bare noun in a safety pattern answers the wrong question
status: confirmed
by: claude
created: 2026-12-11T06:03:59+00:00
concerns: core/house_fixes.py, core/canning_times.py, core/assistant_turn.py
from: commit:6961654d
---
22 of 40 cleaning questions went to the model; house_fixes.CLEANING got 22 rows and a strict house_fix route. canning_times._NEVER_METHOD had a bare 'dishwasher', so 'how do I clean a dishwasher?' got 'Never: dishwasher canning is unsafe'; it now needs a canning word (dishwasher canning, can ... in the dishwasher). The mice smell question matched RULES' keep-mice-out row; a CLEANING row (checked first) now gives the CDC's hantavirus cleanup (air out, never sweep or vacuum dry, bleach 1:10, gloves). Loose end noted: HOT_ELECTRIC still says 'call 911' from older text.
