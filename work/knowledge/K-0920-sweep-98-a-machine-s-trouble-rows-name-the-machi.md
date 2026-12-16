---
id: K-0920
kind: lesson
title: Sweep 98: a machine's trouble rows name the machine
status: confirmed
by: claude
created: 2026-12-16T02:09:28+00:00
concerns: core/equipment_rules.py, core/assistant_turn.py
from: commit:596c8b66e4a35439302fe14239711a509d150ce5
---
Tractor statements went to the model; new TRACTORS rows in core/equipment_rules.py answer them. The nearby check caught a car's clicking starter, a truck's clogged fuel filter and a starter pistol getting tractor answers. Starters, clutches and fuel filters are on every vehicle, so each row now needs 'tractor' in the sentence, and a bare 'the clutch is slipping' stays with the model.
