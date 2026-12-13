---
id: K-0812
kind: lesson
title: Winter sweep: widen a row after its lookahead, not before it
status: confirmed
by: claude
created: 2026-12-13T21:58:59+00:00
concerns: core/house_fixes.py, core/equipment_rules.py
from: commit:7cc9340e
---
The drafty window row ended in a lookahead keeping draft the letter out. I added an insulating-windows alternative between the pattern and that lookahead, so the lookahead bound only to my alternative and my window to draft the letter got the window answer; an older review test caught it. Append a new alternative after any trailing lookahead. Also: an answer that reads his records (the car kit) differs with an empty context, so a sweep test records only answers that don't.
