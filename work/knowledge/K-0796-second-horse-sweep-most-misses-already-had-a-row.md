---
id: K-0796
kind: lesson
title: Second horse sweep: most misses already had a row, only no route
status: confirmed
by: claude
created: 2026-12-13T14:23:56+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:c49de566
---
Of 16 horse misses, six (farrier, colic, heart rate, condition, grooming, clippings) already had an answer in HORSES; they only lacked a route or a word. Check stock_answer on each miss before writing rows. Running every related test file at once ran out of memory here: run them one file at a time.
