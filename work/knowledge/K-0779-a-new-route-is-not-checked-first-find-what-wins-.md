---
id: K-0779
kind: lesson
title: A new route is not checked first: find what wins before it
status: confirmed
by: claude
created: 2026-12-13T08:46:29+00:00
concerns: core/assistant_turn.py, core/lesson_answer.py, core/kitchen_making.py
from: commit:22b3f805
---
In core/assistant_turn.py the _OWN_TOOLS list is checked in order, and the newest sweeps sit in the middle of it, not at the top. In the food storage sweep, canned_life (index 114) and offgrid_rule (124) were ahead of the new making_food route, so store-bought cans and storing onions kept their old answers. List the matching routes with [(i, t) for i, (t, p, *_) in enumerate(_OWN_TOOLS) if p.search(q)] and move the new block ahead of the first wrong one. Even then lesson_answer runs before every route: the gardening dry_store lesson needed a NOT_ASKS entry for storing onions. Also: when a question an older test kept away from a table is now answered properly, change that test to expect the new answer and update its docstring.
