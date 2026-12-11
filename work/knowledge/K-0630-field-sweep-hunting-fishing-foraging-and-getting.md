---
id: K-0630
kind: lesson
title: Field sweep: hunting, fishing, foraging and getting found
status: confirmed
by: claude
created: 2026-12-11T02:06:23+00:00
concerns: core/woods_rules.py, core/lesson_answer.py, core/root_cellar.py, core/assistant_turn.py
from: commit:69502fa3
---
20 of 40 field questions missed code. Most needed only a strict route to core/woods_rules plus a row. Two traps: the whats_biting tool's trigger phrase "best bait" answered catfish bait from an empty catch log, so a woods route for bait-for-a-species now comes first; and lesson_answer's NOT_ASKS dict already had a (fishing, hooks) key further down, so a second entry with that key silently replaced nothing useful (Python keeps the last). Merge into the existing key. Mushrooms: a general how-to-tell question now gets a coded no-rule-tells answer; identifying one from words still stops (None) as before.
