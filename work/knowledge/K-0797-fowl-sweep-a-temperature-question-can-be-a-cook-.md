---
id: K-0797
kind: lesson
title: Fowl sweep: a temperature question can be a cook or a brooder
status: confirmed
by: claude
created: 2026-12-13T14:50:03+00:00
concerns: core/assistant_turn.py, core/livestock_sums.py, core/animal_facts.py
from: commit:be0ec6e6
---
The safe_temp route took "what temperature do turkey poults need?" because turkey is a food. Baby birds (poults, chicks, keets, ducklings, goslings) are now excluded from it; excluding "need" was tried and dropped, since cooks ask what temperature chicken needs to reach. Also, a weekly share of a seasonal layer's eggs rounded to "2 to 2 a week": print it only when it is 3 or more.
