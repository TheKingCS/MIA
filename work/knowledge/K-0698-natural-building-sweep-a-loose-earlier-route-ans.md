---
id: K-0698
kind: lesson
title: Natural building sweep: a loose earlier route answered the wrong topic
status: confirmed
by: claude
created: 2026-12-12T04:30:49+00:00
concerns: core/shop_facts.py, core/assistant_turn.py
from: commit:ce10aeb7
---
The two-stroke route matched any "mix ratio", so "what is the cob mix ratio" got chainsaw fuel. A probe line marked code is not a pass: read the answer head. The new shop_rule route sits before it, whole-sentence, and a test keeps the chainsaw question on two_stroke_mix.
