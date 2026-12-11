---
id: K-0643
kind: lesson
title: Chicken sweep: animal_facts.say answers 'Which animal?' when nothing matches
status: confirmed
by: claude
created: 2026-12-11T06:53:53+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:2266b575
---
21 of 40 flock questions went to the model; core/animal_facts gained HENS and hen_answer(), called in say() after stock_answer, and a strict animal_facts route. say() falls back to 'Which animal? I have goat, sheep, ...' rather than None, so the route must only take shapes a table row answers; the sweep test asserts no routed question gets that fallback. The coop cleaning answer (COOP_CLEANING) already existed and only needed the route.
