---
id: K-0855
kind: lesson
title: A cooking trouble row names the food, never a body part it shares
status: confirmed
by: claude
created: 2026-12-14T20:38:49+00:00
concerns: core/kitchen_making.py, core/assistant_turn.py
from: commit:ecd6dd80
---
Sweep 33 (2026-12-14): the dry chicken row first heard any 'breasts ... dry', which would have given 'my breasts are dry' a cooking answer; it now needs a chicken breast. Gluey mashed potatoes got the mashed potato recipe because a recipe row matched first: a trouble row goes ahead of the recipe for the same food. Undercooked meat gives the USDA safe temperatures in the answer.
