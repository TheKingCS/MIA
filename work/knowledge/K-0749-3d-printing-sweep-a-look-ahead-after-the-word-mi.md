---
id: K-0749
kind: lesson
title: 3D printing sweep: a look-ahead after the word misses words before it
status: confirmed
by: claude
created: 2026-12-12T23:03:13+00:00
concerns: core/craft_rules.py, core/assistant_turn.py
from: commit:5bf0785c
---
A 3D printing sweep sent 39 of 40 questions to the model. A PRINTING table in core/craft_rules answers them. The slicer row first had its exclusions in a look-ahead after the word, so "what meat slicer should I buy?" still matched: an exclusion must be anchored at the start, ^(?![^?]*meat)... A test lists nine outside meanings (guitar stringing, lactose tolerance, a hose nozzle, art prints).
