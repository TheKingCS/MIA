---
id: K-0790
kind: lesson
title: A shared row across animals can give the wrong animal its advice
status: confirmed
by: claude
created: 2026-12-13T11:55:53+00:00
concerns: core/animal_facts.py
from: commit:6d301a8d
---
In the second pig sweep the cattle shot row listed pig among its animals, so a pig got cow, goat and sheep injection sites, though a pig shot goes behind the ear and never in the ham. The fix took pig out of that row and gave pigs their own. Also narrowed a smell row so a question about a pig sense of smell would not get pen odor advice.
