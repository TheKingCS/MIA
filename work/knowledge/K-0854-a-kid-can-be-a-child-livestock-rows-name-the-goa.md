---
id: K-0854
kind: lesson
title: A kid can be a child: livestock rows name the goat
status: confirmed
by: claude
created: 2026-12-14T19:58:30+00:00
concerns: core/animal_facts.py, core/assistant_turn.py
from: commit:b5075f13
---
Sweep 32 (2026-12-14): widening a goat's cough row with 'kids are coughing' and a weak lamb row with 'kids' would have given a parent a goat's answer, and 'does' in a limp row would have matched 'why does my horse go lame'. Rows in STOCK_THREE name the animal (goat kid, newborn kid, bottle kid), never a bare kid or does. A cow's mastitis got the goat's answer because one row listed both; a cow row now comes first.
