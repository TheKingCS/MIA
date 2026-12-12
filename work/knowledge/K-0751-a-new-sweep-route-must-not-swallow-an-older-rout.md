---
id: K-0751
kind: lesson
title: A new sweep route must not swallow an older route's shorter question
status: confirmed
by: claude
created: 2026-12-12T23:30:49+00:00
concerns: core/assistant_turn.py, core/craft_rules.py
from: commit:2781ab51
---
The welding sweep's route took how do I strike an arc with an optional with a stick welder, which captured the plain question the metalwork sweep had already sent to shop_rule. A route listing exact questions should only add the forms that went to the model; make suffixes required when the shorter form already has a home, and run every sweep test after adding one.
