---
id: K-0842
kind: lesson
title: In making_food the table order decides: an early table's broad row beats a later exact one
status: confirmed
by: claude
created: 2026-12-14T14:18:38+00:00
concerns: core/kitchen_making.py
from: commit:5a1c1438
---
Sweep twenty: 'the gravy is lumpy' got the gravy-from-drippings recipe, because that row (an earlier table in making_food's loop) listed 'lumpy' among its words, ahead of COOKING. A new specific row has to go in a table checked before the broad one, or the broad row loses the word. Several old rows only heard 'why did my cake sink?' style questions; the statement ('the cake sank') was added beside it.
