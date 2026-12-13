---
id: K-0763
kind: lesson
title: An outdoor building sweep: OUTDOOR first in shop_facts, look-aheads before the noun
status: confirmed
by: claude
created: 2026-12-13T04:51:57+00:00
concerns: core/shop_facts.py, core/assistant_turn.py
from: commit:5a6185b9
---
Decks, sheds and outdoor building sent 23 of 40 questions to the model. OUTDOOR in shop_facts is checked before FENCING. Two new rows stole older answers (a walkway row took lay a brick path, a leveling row took level ground for a shed); both were narrowed. A ramp row with its trailer exclusion written after the word ramp still matched trailer ramp, because trailer comes before ramp: an exclusion look-ahead has to sit before the [^?]* that reaches the noun. shop_rule has no context, so the railing height says the US code and that others differ.
