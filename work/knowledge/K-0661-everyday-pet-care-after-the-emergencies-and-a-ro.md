---
id: K-0661
kind: lesson
title: Everyday pet care after the emergencies, and a row that names its animal
status: confirmed
by: claude
created: 2026-12-11T14:35:57+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:d51c42dc
---
Forty dog and cat questions went through whole turns; 32 went to the model. animal_facts gained PETS_HOW, checked after PETS so a poisoning is always the vet first. The sweep found a wrong answer: the nail row matched any pet, so a cat got the dog nail answer; a row written for one animal names only that animal.
