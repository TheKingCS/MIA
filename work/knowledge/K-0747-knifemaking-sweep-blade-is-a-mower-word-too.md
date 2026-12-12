---
id: K-0747
kind: lesson
title: Knifemaking sweep: blade is a mower word too
status: confirmed
by: claude
created: 2026-12-12T22:21:44+00:00
concerns: core/craft_rules.py, core/assistant_turn.py
from: commit:e1470ac0
---
A knifemaking sweep sent 34 of 40 questions to the model; a kydex sheath got the leather sheath answer and a knife without a forge got how to build one. A KNIVES table in core/craft_rules answers them. Chip and rust rows say knife, not blade, so a mower blade stays out; the kitchen knife row needs make or forge so sharpening one stays the older row. Quench oil keeps a metal lid and never water.
