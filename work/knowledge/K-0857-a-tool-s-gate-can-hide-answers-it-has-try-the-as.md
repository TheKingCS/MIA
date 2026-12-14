---
id: K-0857
kind: lesson
title: A tool's gate can hide answers it has: try 'the' as well as 'my'
status: confirmed
by: claude
created: 2026-12-14T21:12:16+00:00
concerns: core/garden_trouble.py, core/assistant_turn.py
from: commit:8539f38c
---
Sweep 35 (2026-12-14): garden_trouble's _ASK gate heard 'my tomatoes are splitting' but not 'the tomatoes are splitting', so eight troubles with answers went to the model and the all-tables check showed them empty. The gate now hears 'the' and a named crop (never a bare 'the', which would let any sentence through to its rows). When the all-tables check finds nothing, retry the sentence as 'my ...' before writing a row.
