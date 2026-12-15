---
id: K-0905
kind: lesson
title: Grain and mushroom trouble rows need guards against the kitchen
status: confirmed
by: claude
created: 2026-12-15T18:40:10+00:00
concerns: core/land_rules.py, core/making_facts.py
from: commit:b0b8838248e75011578976534c7f472add6eb016
---
Sweep 83's first drafts would have answered 'the whole wheat bread came out flat' with lodged grain, 'how do I dry mushrooms' with aborted pins, 'my ear is moldy' with moldy corn and any 'smut' with grain smut. Fixed with a lookahead keeping bread, flour, dough and beer out of the lodging row, pins only for a bare 'dry', 'ears of corn' instead of 'ear', and smut tied to a grain or a kind of smut. A crop word shared with the kitchen needs a guard.
