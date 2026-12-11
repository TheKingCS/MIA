---
id: K-0646
kind: lesson
title: Planting sweep: crop guides and planting questions in code
status: confirmed
by: claude
created: 2026-12-11T08:05:39+00:00
concerns: core/crop_growing.py, core/assistant_turn.py
from: commit:ee093fb8
---
Seventeen crops got _GROW + crop rows in crop_growing.RULES, most exact first (zucchini before squash, watermelon before melons, basil before herbs), and the crop route lookahead gained them. Planting questions with no crop (seed depth, saving and testing seed, pruning tomatoes, trellising, fertilizing, N-P-K) went at the top of GARDEN_HOW with a strict grow_rule route. What went wrong: a broad "when should I fertilize" row took "when should I fertilize tomatoes" from its better tomato row; it now needs garden or vegetables. "What can I plant in March" stays with the model, as it needs his frost dates.
