---
id: K-0795
kind: lesson
title: Sheep sweep: widen older sheep rows instead of adding new ones
status: confirmed
by: claude
created: 2026-12-13T13:51:16+00:00
concerns: core/animal_facts.py
from: commit:11084aae
---
Fencing and raw wool already had sheep rows in STOCK; new rows in SHEEP_TWO (checked earlier) took their questions and broke older sweeps. Search animal_facts for an existing answer before writing a row, and widen it. A hay question about sheep in winter is kept off the shelter row with a lookahead.
