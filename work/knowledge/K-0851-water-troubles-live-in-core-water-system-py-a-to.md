---
id: K-0851
kind: lesson
title: Water troubles live in core/water_system.py, a tool the rule-table check missed
status: confirmed
by: claude
created: 2026-12-14T18:53:56+00:00
concerns: core/water_system.py, core/offgrid_rules.py
from: commit:b9a67abd
---
Sweep twenty-nine: nine water statements already had answers in water_system.water_rule (one argument, not context and words), which a check over core/*_rules and *_facts didn't call, so only their routes were missing. A new 'well is going dry' alternative took the home water sweep's 'A well running low' answer; the run caught it, and the new row now hears only a well that went dry. Hard water already had an offgrid answer: widened there rather than a second row.
