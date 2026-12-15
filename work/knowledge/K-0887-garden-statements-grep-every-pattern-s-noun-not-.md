---
id: K-0887
kind: lesson
title: Garden statements: grep every pattern's noun, not only the table you add to
status: confirmed
by: claude
created: 2026-12-15T10:22:12+00:00
concerns: core/crop_growing.py, core/garden_trouble.py, core/assistant_turn.py
from: commit:0d8b44824ee5f1b5cf0aeb58d2060d98945da62b
---
Sweep 65 wrote a peppers-dropping-flowers row in crop_growing's SPRING_GARDEN, but an older crop_growing row ('Peppers not setting fruit') already heard 'pepper blossoms dropping'; an older garden test caught the new row shadowing it. Mine was removed and the old row widened for 'dropping their flowers'. Also: garden_trouble only answers crops its _ASK gate names, so 'the eggplant has tiny holes in the leaves' needed eggplant added there before its flea beetle row was reached.
