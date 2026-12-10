---
id: K-0595
kind: implementation
title: Hens without food or water (animal_facts.HENS_WITHOUT)
status: confirmed
by: claude
created: 2026-12-10T11:05:34+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:c6d227db
---
A survival sweep miss: 'how long can chickens go without food?'. Added as a fixed answer in core/animal_facts.say, matched only with chickens/hens/flock + go/last/survive + 'without food/feed/water', and a route for chickens only. Other animals were left out on purpose: 'how long can goats go...' would fall through say() to gestation by its 'how long' words, so a route for them needs their own answers first.
