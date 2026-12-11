---
id: K-0653
kind: lesson
title: Winter sweep two: a WINTER table first in offgrid_rule
status: confirmed
by: claude
created: 2026-12-11T10:41:16+00:00
concerns: core/offgrid_rules.py, core/animal_facts.py, core/assistant_turn.py
from: commit:360a3bb8
---
Twenty-four winter rows became offgrid_rules.WINTER, checked before PREPARE and RULES, plus three animal rows and two strict routes. What went wrong: the goats-in-winter row took "how cold is too cold for goats" from the COLD table (the seventieth sweep test caught it); a phone-battery row first said battery, which would have taken a solar battery bank in the cold. Both narrowed with anchored lookaheads or a narrower subject.
