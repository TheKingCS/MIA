---
id: K-0866
kind: lesson
title: Appliance rows go in APPLIANCES, which a hair dryer or a vehicle never reaches
status: confirmed
by: claude
created: 2026-12-15T00:52:24+00:00
concerns: core/house_fixes.py, core/assistant_turn.py
from: commit:61711b70
---
A forty-fourth mixed sweep added appliance rows to house_fixes' APPLIANCES table, which house_fix skips when _NOT_APPLIANCE hears a hair dryer or a camper, so 'the hair dryer is too hot' gets no dryer answer. A fridge that isn't cold or is noisy was left to home_trouble's food-first answer. Sweep 30 had listed 'the dehumidifier is full' as a sentence to leave unrouted; it now has its own row, so it came off that list with a comment.
