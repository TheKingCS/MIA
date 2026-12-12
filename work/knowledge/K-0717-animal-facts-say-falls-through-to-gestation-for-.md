---
id: K-0717
kind: lesson
title: animal_facts.say falls through to gestation for any animal name
status: confirmed
by: claude
created: 2026-12-12T11:49:42+00:00
concerns: core/animal_facts.py, tests/test_predator_sweep.py
from: commit:e0ae51e9
---
In the predator sweep, animal_facts.say answered "can a donkey guard sheep?" and "keep stray dogs away from my livestock" with a sheep or dog gestation, because say() ends in the gestation lookup for any animal named. Predator rows go first in stock_answer (PREDATORS) so they answer before it; any new animal-topic table should too.
