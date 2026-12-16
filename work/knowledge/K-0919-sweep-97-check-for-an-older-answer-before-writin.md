---
id: K-0919
kind: lesson
title: Sweep 97: check for an older answer before writing a broad row
status: confirmed
by: claude
created: 2026-12-16T01:38:28+00:00
concerns: core/house_fixes.py, core/assistant_turn.py
from: commit:733bd8c46b7d8cba90f8ce9252cfe06e1207aa53
---
Concrete, paint and drywall statements went to the model; new INTERIOR rows in core/house_fixes.py answer them. A screw-and-nail pop row took 'nail pop' questions from the older 'Fixing a nail pop' answer, and two earlier tests caught it; it now covers screws in a wall only. Plaster, texture and mud also mean a cast, a soup and the yard, so those rows need house words.
