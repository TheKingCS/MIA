---
id: K-0680
kind: lesson
title: Wild mushroom answers in code all end with the expert in hand
status: confirmed
by: claude
created: 2026-12-11T22:44:54+00:00
concerns: core/woods_rules.py
from: commit:1331ad68
---
Foraging sweep: general mushroom questions (morels, false morels, death caps, chanterelles, chicken of the woods, spore prints, cleaning) now answer in woods_rules, each ending with the shared ID sentence (an experienced forager or club identifies it in hand; never from words or a picture). The lookalike pairs (chanterelle vs jack-o-lantern) are named but their tells are not taught. The older None row still sends "is this mushroom a morel?" to the model; new rows exclude this/these/that/identify so they never take it.
