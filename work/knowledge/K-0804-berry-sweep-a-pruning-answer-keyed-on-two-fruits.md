---
id: K-0804
kind: lesson
title: Berry sweep: a pruning answer keyed on two fruits answered both with one
status: confirmed
by: claude
created: 2026-12-13T17:55:32+00:00
concerns: core/crop_growing.py, core/orchard.py, core/garden_facts.py
from: commit:b5b1eec7
---
prune_when matched raspberries and blackberries together and returned the whole bramble answer, which opens with red raspberries, so a blackberry question read as a raspberry answer. Blackberries asked alone now get BLACKBERRIES. The family-count tool returned "Which crop?" for strawberries because the food plan counts only vegetable staples; berries now have their own per-person figures (_BERRY_PER). The winterizing row first ended in (winter|$), which never matches after [^?]* stops at the question mark: end a pattern on a word, not on the line end.
