---
id: K-0798
kind: lesson
title: Third goat sweep: a row that names no animal takes every animal
status: confirmed
by: claude
created: 2026-12-13T15:14:32+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:8241a031
---
The clippings row matched any grass clippings question and answered for horses, so a goat got the horses answer. A row whose pattern names no animal needs a lookahead that skips the other animals, or the animal named in it. Chicken feed for goats went to the flock tool: an animal_facts route sends it to the goat row.
