---
id: K-0900
kind: lesson
title: Sugaring and foraging sweep: food words have other meanings, and wild food carries a warning
status: confirmed
by: claude
created: 2026-12-15T16:22:53+00:00
concerns: core/woods_rules.py, core/land_rules.py, core/assistant_turn.py
from: commit:e4f779c79723f595de7ce22756ed60be97d90e25
---
Sweep 78 found every foraged or sugaring word has an everyday twin: syrup (simple, cough, pancake, elderberry), a puffball jacket, berries 'in' the freezer, poison sumac, 'the taps' (faucets, left with the model). Each new row got a lookahead or narrower verbs after calling woods_rule and land_rule directly on those twins. Wild mushroom answers (morels, puffballs) end with woods_rules.ID, the never-identify-from-words warning, and the puffball answer says why each one is cut in half (a young Amanita in its egg). Two old rows were widened, not duplicated: ripe persimmons ('puckery') and harvesting black walnuts ('falling').
