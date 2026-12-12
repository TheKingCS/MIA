---
id: K-0736
kind: lesson
title: Tax answers: US only, and never a figure that changes yearly said as fixed
status: confirmed
by: claude
created: 2026-12-12T19:10:39+00:00
concerns: core/money_rules.py, core/assistant_turn.py
from: commit:c1e5f2f2
---
The bookkeeping sweep answered 36 maker tax and books questions. Tax rules go through _us_rule with _BOOKS_ELSE for other countries; the money sense (COGS, margin, break-even, an hourly rate) is everyone s. Figures the IRS changes each year (the standard mileage rate, the 1099-K threshold) are said as set yearly with a pointer to look up this year s, never as a fixed number; the one fixed figure (the de minimis small-item amount) goes through region.money in a callable row. A broad records row stole the rules sweep s farm-records question; it now starts with a negative look-ahead for farm.
