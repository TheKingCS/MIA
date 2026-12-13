---
id: K-0757
kind: lesson
title: A lesson that names a food can still be the wrong step for it
status: confirmed
by: claude
created: 2026-12-13T02:19:48+00:00
concerns: core/lesson_answer.py, core/kitchen_making.py, core/assistant_turn.py
from: commit:bf444b55
---
The preserving course's freeze-and-dry lesson listed make jerky among its asks, so how do I make jerky got its step on drying herbs and fruit, which leaves out heating the meat to 160 F. NOT_ASKS for (preserving, freeze_dry) now steps aside for jerky, and the question routes to kitchen_sums.jerky_time. Dangerous cures (salami, prosciutto) point to a tested recipe and a scale rather than improvising.
