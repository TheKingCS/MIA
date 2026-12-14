---
id: K-0849
kind: lesson
title: Check a near answer's wording before trusting it covers a statement
status: confirmed
by: claude
created: 2026-12-14T18:00:15+00:00
concerns: core/kitchen_making.py
from: commit:a30422d8
---
Sweep twenty-seven: making_food already answered 'the pickles are hollow' (soft pickles) and 'the bread is gummy in the middle' (dense bread), so a probe showed code, but the causes differ: hollow is a cucumber picked too long before pickling, gummy is underbaked or cut hot. Read the answer, not just whether there is one. The run also caught a new 'starter not bubbling' row taking 'starter not rising' from the brewing sweep's row, which already had 'not bubbl': widen the older row with the missing words ('isn't bubbling') instead.
