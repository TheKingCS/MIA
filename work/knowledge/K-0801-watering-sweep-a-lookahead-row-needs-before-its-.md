---
id: K-0801
kind: lesson
title: Watering sweep: a lookahead row needs [^?]*? before its alternatives
status: confirmed
by: claude
created: 2026-12-13T16:29:13+00:00
concerns: core/crop_growing.py
from: commit:764d2a55
---
A row written ^(?!...)(?:\b...) anchors its alternatives to the start, so "can I water my garden with a rain barrel" never matched and fell to the model. Write ^(?!...)[^?]*?(?:...). Also: a garden watering row naming plants took houseplant questions (an overwatered plant, watering while away): name the garden or beds.
