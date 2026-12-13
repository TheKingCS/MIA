---
id: K-0786
kind: lesson
title: Run the topic tests before adding rows: older sweeps may already answer
status: confirmed
by: claude
created: 2026-12-13T11:36:43+00:00
concerns: core/animal_facts.py
from: commit:ab1b7885
---
In the fifth bee sweep, new rows for mites, treating and crystallized honey broke six older bee tests: earlier sweeps already had those answers, and the misses were only phrasings their patterns missed ("treat for mites" with the verb first, "check for varroa mites" with nothing after). Widening the older rows beat duplicating them. Bare "mites" stays the which-animal question, since hens and goats get mites too.
