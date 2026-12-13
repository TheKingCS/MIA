---
id: K-0782
kind: lesson
title: Only some loops in house_fix call function rows
status: confirmed
by: claude
created: 2026-12-13T10:34:46+00:00
concerns: core/house_fixes.py
from: commit:6b08aafd
---
core/house_fixes.house_fix checks two lists: rows before the _NOT_HOUSE exclusion and rows after it. Only the second loop called a row that is a function of context (a country rule like _bury_depth), so the organizing sweep's _tax_records crashed with "function object is not subscriptable" in the first. The first loop now calls them too. When a table holds a callable row, check the loop that reads it.
