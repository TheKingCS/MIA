---
id: K-0514
kind: lesson
title: Reading what he already has means each item, not the whole clause
status: confirmed
by: claude
created: 2026-12-01T21:15:24+00:00
concerns: core/offgrid_cost.py, core/assistant_turn.py
from: file:core/offgrid_cost.py, review:2026-12-01-offgrid-cost
---
Built core/offgrid_cost.py ("what would it cost to go fully off grid?"): power and battery sized by eng_calcs solar_array, backup, a well and a wood stove, totalled, leaving out what he says he has. A fresh review found the first has() dropped a whole clause on any negation word, so "we have a well and no generator" lost the well, and "what would it cost to go off grid we already have a well" (no comma) lost it to "would". Now: asking clauses (do I, need, have to, if we had) are skipped; a denial is looked for only just before his "have" or with "no" right before the item; clauses split before "we have". Also: a route answering a price must not take "what would it take" (that asks what he needs, not its cost).
