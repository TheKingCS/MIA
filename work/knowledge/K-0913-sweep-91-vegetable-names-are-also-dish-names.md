---
id: K-0913
kind: lesson
title: Sweep 91: vegetable names are also dish names
status: confirmed
by: claude
created: 2026-12-15T22:23:51+00:00
concerns: core/crop_growing.py, core/assistant_turn.py
from: commit:bca899ce8cf7baf221b572bab8a1553a72cd7f5e
---
Greens, bean and pea statements went to the model; new GARDEN_SEASON rows answer them. The nearby check caught 'the cauliflower rice is brown' getting the brown cauliflower heads answer, so the shared dish guard now also excludes rice, mash, roasted and steamed. A row about a vegetable in the garden needs a guard against the same vegetable as food.
