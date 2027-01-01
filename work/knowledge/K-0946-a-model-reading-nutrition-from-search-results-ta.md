---
id: K-0946
kind: lesson
title: A model reading nutrition from search results takes the wrong row: check it in code
status: confirmed
by: claude
created: 2026-12-31T00:01:37+00:00
concerns: core/meal_lookup.py
from: dec:DEC-0053
---
Asked for 6 tenders, a side of okra and dumplings, the local model took the grilled tenders' numbers over the fried, and the whole platter's 1,140 calories for a side of dumplings, both truly written in the results. So core/meal_lookup.py keeps a number only when its result names the place and food, the words before it aren't a platter's, the macros add up to the calories, and the answers for one food agree; otherwise the food is logged with no number. Try a new extraction prompt on the real model with trap rows beside the right one: tests with a stand-in answer all passed before this was found.
