---
id: K-0672
kind: lesson
title: Small stock sweep: a feeding row must not hear feeding one animal to another
status: confirmed
by: claude
created: 2026-12-11T19:57:53+00:00
concerns: core/animal_facts.py
from: commit:6265a1ce
---
The rabbit, duck, turkey, quail and goose feeding rows end with a negative lookahead for "to", so "how much should I feed my rabbit to my dog" stays the dog's feeding answer; a test checks it. Animals not in GESTATION (quail, turkeys, geese, guineas) fell to "which animal?" and rabbits to their gestation, so every care question for them needs its own row.
