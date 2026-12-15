---
id: K-0872
kind: lesson
title: Sweep 50: chickens, ducks, rabbits and turkeys said as they are
status: confirmed
by: claude
created: 2026-12-15T04:04:27+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:be9d821337a0e3178cfdfb2bc7642dd2cd2b8671
---
Half the misses had answers in animal_facts already (pecking, bumblefoot, pasty butt, blood spots, mites, ear mites, dirty eggs); several older rows only heard 'my' or 'our', so they were widened to 'the'. animal_care answers 'blood in the eggs' with blood on the shell, so that sentence routes to animal_facts' blood spot answer. Grepping every animal module for each noun first kept this sweep free of duplicate rows.
