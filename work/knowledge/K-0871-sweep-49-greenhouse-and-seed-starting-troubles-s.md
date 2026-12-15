---
id: K-0871
kind: lesson
title: Sweep 49: greenhouse and seed-starting troubles said as they are
status: confirmed
by: claude
created: 2026-12-15T03:35:09+00:00
concerns: core/crop_growing.py, core/assistant_turn.py
from: commit:f1bf8d867ae7e78f3609fba69e244210e745ae17
---
The seeds-not-sprouting row missed 'aren't sprouting' because its alternation ended in sprout\b; sprout\w* fixed it. 'The seedlings got sunburned' reached fix_rules' answer for a person, so a plant row comes first and the route names seedlings. A fungus gnat row I added duplicated INDOOR_HOW's (its pattern only heard 'how do I get rid of'): an older test caught it, and the old row now hears the statement. 'Is the greenhouse too hot?' stays greenhouse_link's live reading; only the statement gets the rule of thumb.
