---
id: K-0937
kind: lesson
title: A new answer that names the vet can take an animal emergency's place
status: confirmed
by: claude
created: 2026-12-17T03:36:51+00:00
concerns: core/animal_facts.py, core/animal_floor.py
from: commit:90db4432
---
Sweep 127 added plain answers for a dog not eating or throwing up. core/animal_floor lets an animal's own answer stand in for its poisoning answer whenever that answer mentions the vet, so "my dog drank pond water and is throwing up" lost its vet-now-and-keep-the-package answer. Fixed by making those rows step aside when something was eaten, drunk or gotten into. Before adding a pet or livestock answer that mentions the vet, run tests/test_animal_emergencies.py; the sweep's usual test set had not included it.
