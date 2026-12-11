---
id: K-0650
kind: lesson
title: Repair sweep: house_fixes rows first, one fixture's pressure kept
status: confirmed
by: claude
created: 2026-12-11T09:30:10+00:00
concerns: core/house_fixes.py, core/assistant_turn.py
from: commit:cd50dd42
---
Thirteen rows went at the top of house_fixes.RULES with one strict route. What went wrong: the whole-house low water pressure row took "low water pressure in my shower" from the one-shower row (the seventy-sixth sweep test caught it), and a hole in a screen would have caught a phone screen; both now use an anchored ^(?!...) lookahead. Twice in this session a .replace that trimmed old[:-1] also cut a closing quote: write the full new text instead of slicing.
