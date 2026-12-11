---
id: K-0662
kind: lesson
title: Laundry and cleaning in code; a sink is not a pan
status: confirmed
by: claude
created: 2026-12-11T14:58:07+00:00
concerns: core/house_fixes.py, core/assistant_turn.py
from: commit:5a395f1e
---
Forty laundry and cleaning questions went through whole turns; 19 went to the model. house_fixes.CLEANING gained first rows and a whole-sentence route. The sweep found a wrong answer: "cast iron" matched the frying pan row, so an enameled cast iron sink got seasoning advice; a sink row now comes first. Answers that use vinegar or peroxide say what never to mix.
