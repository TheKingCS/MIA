---
id: K-0912
kind: lesson
title: Sweep 90: crop rows need dish and other-crop guards
status: confirmed
by: claude
created: 2026-12-15T21:56:35+00:00
concerns: core/crop_growing.py, core/assistant_turn.py
from: commit:54136c46f940fdf1186cd68ae64060e9f9505c4b
---
Tomato, pepper and eggplant statements went to the model. New GARDEN_SEASON rows in core/crop_growing.py answer them. The nearby check caught 'my eggplant parmesan is bitter' and 'the flea beetles are on the radishes' matching eggplant rows: crop words also name dishes, and a pest row written for one crop must name that crop. Rows now exclude sauce, salsa, stuffed, canned and dish words, and the flea beetle row needs 'eggplant'.
