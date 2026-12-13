---
id: K-0758
kind: lesson
title: Fences are named after animals and the animal rules take them
status: confirmed
by: claude
created: 2026-12-13T03:28:46+00:00
concerns: core/shop_facts.py, core/animal_facts.py, core/assistant_turn.py
from: commit:4e7e9456
---
The fencing sweep found animal_facts.say reading split rail fence as a hive split, hog panel trellis as a pig pregnancy and fencing a garden from rabbits as a rabbit pregnancy. They went to the model before, so no one heard it, but a route that sends a fence to animal_facts would. The fencing route sends them to shop_rule, and tests/test_fencing_sweep.py pins it.
