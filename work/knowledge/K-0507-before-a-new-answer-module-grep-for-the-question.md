---
id: K-0507
kind: lesson
title: Before a new answer module, grep for the question's own words: one may already answer it
status: confirmed
by: claude
created: 2026-12-01T14:13:28+00:00
concerns: core/money_leaks.py, core/money_periods.py, core/assistant_turn.py
from: commit:3f3fc75c
---
On 2026-12-01 the tenth live sweep's "where am I losing money?" was built as core/money_leaks.py with its own biggest-categories and over-usual logic. A fresh review found core/money_periods.cut_back (2026-11-26) already answered "where can I cut back?" and money_periods.biggest "where does my money go": the new module disagreed with them (Medical listed as a cut, a month not pro-rated) and took "what should I cut?", which tests/test_cut_back.py had kept away on purpose. Rebuilt on cut_back, adding only what it doesn't show (late bills, unused subscriptions, products under cost). Before writing a module for a sweep's miss: grep core/ for the question's key words and the tool names in its domain, read the routes in assistant_turn that sit near it, and grep tests/ for the sentence (a test may say it must NOT be routed). Each sweep this day also had a fresh reviewer before commit; each found real bugs (a hen taken off with no undo, "I picked a fight" logged as a harvest, a pond's standing stock as its harvest), so keep doing that.
