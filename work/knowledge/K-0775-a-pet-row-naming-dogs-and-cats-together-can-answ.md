---
id: K-0775
kind: lesson
title: A pet row naming dogs and cats together can answer the wrong animal
status: confirmed
by: claude
created: 2026-12-13T07:38:06+00:00
concerns: core/animal_facts.py
from: commit:fff64ade
---
In core/animal_facts.py the dog feeding row in PETS matched any pet word (_PET covers cats and kittens), so "how much should I feed my cat?" got the dog answer before PETS_HOW could give the cat one. PETS is checked first, so a wide row there wins over every later table: the row now skips cats, kittens and puppies. The third pet sweep also found that a bare "litter box" row and a new-cat row took narrower questions (a cat not using the box, a cat meeting a dog); both got look-aheads. When adding PETS_THREE, probe every question through say() first: the later table only answers if nothing before it matches.
