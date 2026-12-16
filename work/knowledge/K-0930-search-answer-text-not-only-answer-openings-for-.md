---
id: K-0930
kind: lesson
title: Search answer text, not only answer openings, for duplicates
status: confirmed
by: claude
created: 2026-12-16T08:37:09+00:00
concerns: core/animal_facts.py
from: commit:5f126f9095de3f3b1f456d0274d05239abcae098
---
Sweep 108 wrote a cow-in-heat row though 'A cow in heat (every 21 days' existed; the grep looked for 'is in heat' and the old answer opened differently. The cattle sweep's test caught it, and the old row was widened instead. Before a new row, run the tool on two or three phrasings (question and statement) and grep the topic noun alone.
