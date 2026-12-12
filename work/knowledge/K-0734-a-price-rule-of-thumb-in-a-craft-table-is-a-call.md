---
id: K-0734
kind: lesson
title: A price rule of thumb in a craft table is a callable row with region.money
status: confirmed
by: claude
created: 2026-12-12T18:25:43+00:00
concerns: core/craft_rules.py, core/assistant_turn.py
from: commit:b6569064
---
The lumber sweep needed a walnut log price range. Static rows cannot carry money, so _walnut_log is a callable row (craft_rule calls answer(context)) that formats its figures with core.region.money, hedged as rough and ending in get bids and scale the log. Questions that already had a tool for the person own numbers (board feet in a log, log_board_feet) were routed to that tool rather than a static row.
