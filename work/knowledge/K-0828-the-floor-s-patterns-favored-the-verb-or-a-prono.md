---
id: K-0828
kind: lesson
title: The floor's patterns favored the verb or a pronoun first; statements put the part first
status: confirmed
by: claude
created: 2026-12-14T04:18:46+00:00
concerns: core/first_aid_floor.py
from: commit:9df5a118
---
A sweep of 30 emergencies said as statements (2026-12-14) found five the floor missed, all for the same reason: the patterns were written around a pronoun or a verb leading ('he is bleeding', 'cut his finger off', 'kicked him in the head', 'slurring' only under hypothermia). Said the way people blurt them ('my leg is bleeding and won't stop', 'my finger got cut off', 'the horse kicked my son in the head', 'my grandpa is confused and slurring', 'my skin got lye on it'), they reached the model. Each fix only widens, and its test pairs it with nearby everyday words that must stay quiet (lye soap, brakes bleeding air, cut off in traffic). A broad 'lye ... burn' was dropped before commit because 'does lye burn your skin?' would have raised an alarm.
