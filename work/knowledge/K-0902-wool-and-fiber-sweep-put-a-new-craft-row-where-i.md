---
id: K-0902
kind: lesson
title: Wool and fiber sweep: put a new craft row where it's checked first
status: confirmed
by: claude
created: 2026-12-15T17:23:41+00:00
concerns: core/craft_rules.py, core/animal_facts.py, core/assistant_turn.py
from: commit:92dfa9ae95f5cd873694cc51b708228b457edc4a
---
Sweep 80's fiber rows went into craft_rules' MEND_TWO, the first table craft_rule checks, because FIBER sits after LEATHERGOODS and similar tables whose broad rows (leather dye 'blotchy', any 'spinning wheel') would answer first. Two older animal_facts rows that matched any mention (any 'angora', and in sweep 79 any 'milking machine') got a negative lookahead so the specific trouble reaches its own row. Sentences whose noun has two homes were left with the model: 'the shears are dull' (garden or sheep shears), 'the dye came out blotchy' (leather or wool).
