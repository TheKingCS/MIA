---
id: K-0848
kind: lesson
title: A tool that answers only some openings hides its rows from a direct check
status: confirmed
by: claude
created: 2026-12-14T17:30:28+00:00
concerns: core/land_rules.py, core/garden_trouble.py
from: commit:2500a2b1
---
Sweep twenty-six: garden_trouble.trouble answers only words its _ASK hears ('my ...', 'the deer ...'), so a check that called it with 'the strawberries are getting eaten' found nothing, and a duplicate land_rules row was written for an answer sweep sixteen already pins; the run caught it. Before writing a row, call each likely tool with a 'my ...' form too, or grep the answer tables for the subject. The same run caught a widened 'stake a young tree' alternative stealing tree_sweep's 'Staking a new tree': add only the statement's own words.
