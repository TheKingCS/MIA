---
id: K-0924
kind: lesson
title: A berry word inside a longer word misses a word-boundary pattern
status: confirmed
by: claude
created: 2026-12-16T04:53:01+00:00
concerns: core/land_rules.py, core/assistant_turn.py
from: commit:b3993de37d49c8b4aef2d68f5cf457f045b4bd6c
---
Sweep 102: 'the birds are eating the strawberries' never reached the birds-on-berries answer because its pattern used \bberr, and 'strawberries' has no boundary before berr; \w*berr\w* fixed it. Fruit names are also baking names (blueberry muffins, gooseberry pie, rhubarb pie), so new fruit-trouble rows carry a food lookahead, and Japanese beetle grubs stay on the lawn answer.
