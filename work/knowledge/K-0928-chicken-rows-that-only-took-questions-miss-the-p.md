---
id: K-0928
kind: lesson
title: Chicken rows that only took questions miss the plain statement
status: confirmed
by: claude
created: 2026-12-16T07:13:12+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:5181342f9200e0e69cf226b69bf1a41f466823fb
---
Sweep 106: four chicken answers existed (blood spots, molting, pasty butt, a pale comb) but their patterns were built for 'why are my hens molting' or 'pale comb'; 'the chickens are molting' fell to 'which animal?'. Widening each with the statement form beat new rows. 'Comb' is also honeycomb, so the comb rows need a hen, rooster or chicken word.
