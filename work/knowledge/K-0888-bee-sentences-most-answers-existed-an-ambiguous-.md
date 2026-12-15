---
id: K-0888
kind: lesson
title: Bee sentences: most answers existed; an ambiguous noun stays with the model
status: confirmed
by: claude
created: 2026-12-15T10:50:15+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:0e05393d6c16b8055a72148cf25dced1191a93ec
---
Sweep 66 found animal_facts already answered most beekeeping troubles; they just weren't routed, or a row wanted a fuller name ('small hive beetles', 'bee smoker'). 'The smoker won't stay lit' was left with the model on purpose, because a meat smoker is as likely as a bee smoker. Also: animal_facts.say can return an empty string, not None, for words it can't place, so a test for 'no answer' should check falsiness.
