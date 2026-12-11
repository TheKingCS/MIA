---
id: K-0636
kind: lesson
title: Garden sweep two: early-checked rows must not undo older keep-aways
status: confirmed
by: claude
created: 2026-12-11T04:26:50+00:00
concerns: core/crop_growing.py, core/crop_rotation.py, core/assistant_turn.py
from: commit:07998fc3
---
21 of 40 garden questions went to the model; core/crop_growing.GARDEN_HOW answers them and is checked before _NOT_GROWING, and crop_rotation gives ROTATION_RULE with no plan. Because GARDEN_HOW runs before the keep-away check, its wording must be as narrow as a route: 'goes well with' took 'what goes well with steak', and a bare 'companions for' took 'good companions for my kids' (an older test caught it). Both were narrowed to garden context. Sweet potatoes and potatoes in a bucket had been kept away only because the plain potato guide would have answered them wrongly; they now have their own answers, so the old keep-away tests were changed to expect them.
