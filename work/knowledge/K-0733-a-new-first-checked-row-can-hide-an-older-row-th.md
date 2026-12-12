---
id: K-0733
kind: lesson
title: A new first-checked row can hide an older row that carries a safety line
status: confirmed
by: claude
created: 2026-12-12T18:04:46+00:00
concerns: core/craft_rules.py, core/assistant_turn.py, core/shop_sums.py
from: commit:ca77195c
---
In the woodturning sweep a new spoon-finish row in WOODTURN (checked first) took the question from the older WOOD_HOW row, which carried the warning that oily rags can catch fire on their own; test_woodworking_sweep caught it. The fix was to drop the new row and widen the older one. Before adding a row, check what the table already answers for close wordings, and when an old row has a safety line (rags, face shield, respirator), keep it or carry the line into the new row. Also: a route in shop_sums (food_safe_finish) had claimed spoons and bowls with a cutting-board answer; it now keeps cutting boards only.
