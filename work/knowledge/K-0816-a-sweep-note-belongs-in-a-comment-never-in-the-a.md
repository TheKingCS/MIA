---
id: K-0816
kind: lesson
title: A sweep note belongs in a comment, never in the answer string
status: confirmed
by: claude
created: 2026-12-13T23:50:45+00:00
concerns: core/offgrid_rules.py, core/animal_facts.py, tests/test_homestead_fall_sweep.py
from: commit:5a5d2d6a
---
In a fall sweep the irrigation row's dated note (a fall sweep, 2026-12-13) was written inside the answer text, so MIA would have said it aloud; the probe output showed it. It moved to a comment above the row, and the fall sweep's test now checks no answer carries a dated sweep note (sweep followed by a year, since chimney sweep is a real phrase). Also: a broad hens-in-winter row (winterize ... chickens) took how do I winterize a chicken waterer from an older row; a leading lookahead keeps waterers, feeders and eggs off it.
