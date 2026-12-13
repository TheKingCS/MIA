---
id: K-0788
kind: lesson
title: An animal answer that falls back hides misses
status: confirmed
by: claude
created: 2026-12-13T11:45:35+00:00
concerns: core/animal_facts.py
from: commit:03821f20
---
In the second goat sweep, animal_facts.say answered any unmatched goat question with the gestation answer, so calling the tool directly looked like an answer. Check the start of each answer, not just that one came back. Word order also mattered: "what breed of goat is best for milk" puts best after breed, so the breed rows needed both orders.
