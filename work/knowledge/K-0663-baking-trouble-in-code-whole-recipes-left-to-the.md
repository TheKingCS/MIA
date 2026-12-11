---
id: K-0663
kind: lesson
title: Baking trouble in code, whole recipes left to the model
status: confirmed
by: claude
created: 2026-12-11T15:21:59+00:00
concerns: core/kitchen_making.py, core/assistant_turn.py
from: commit:9ced7eb5
---
Forty baking questions went through whole turns; 33 went to the model. Only troubleshooting and technique were moved into kitchen_making (19 rows, first, with a whole-sentence route): a whole recipe such as how do I make biscuits stays the model, which can use his own recipes; a test keeps it so.
