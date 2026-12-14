---
id: K-0839
kind: lesson
title: House troubles said as statements mostly need a route, not a new answer
status: confirmed
by: claude
created: 2026-12-14T12:01:06+00:00
concerns: core/house_fixes.py, core/assistant_turn.py
from: commit:a9b2e948
---
Sweep seventeen: of 13 house troubles that went to the model ('there are ants in the kitchen', 'there's no hot water'), 10 already had a house_fixes row; only a question form was routed. Check each miss against the table first (cand6) and route the statement; only 3 needed new rows. Keep backticks out of unquoted shell heredocs: one ran as a command and blanked a word in the notes.
