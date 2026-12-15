---
id: K-0907
kind: lesson
title: Older broad horse rows shadow narrow ones in a later table
status: confirmed
by: claude
created: 2026-12-15T19:26:48+00:00
concerns: core/animal_facts.py
from: commit:a7781922e8f420e3799c7704dc7724e246ab06ec
---
Sweep 85's HORSES_TWO rows sit after HORSES, so 'the horse won't take the bit' got the bites row (it matches 'bit') and 'the horse is pulling back when tied' the general tying row. Each older row got a lookahead stepping aside ('the bit', 'pull back'). Tack words also live elsewhere: a drill bit, a baby's scratches, a rolling trailer and a deer's bucks needed guards, and 'the bit is too small' alone stays with the model.
