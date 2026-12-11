---
id: K-0665
kind: lesson
title: Search the whole module for an answer before adding a row
status: confirmed
by: claude
created: 2026-12-11T16:07:21+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:3a5380b7
---
Forty chicken questions went through whole turns; 18 went to the model. animal_facts.HENS gained first rows and a whole-sentence route. A new hens-per-rooster row duplicated HENS_PER_ROOSTER, which say() checks outside the tables; the forty-second sweep caught it. The new row was removed and the older check widened to hear chickens per rooster. Grep the module for the topic, not only the table being added to.
