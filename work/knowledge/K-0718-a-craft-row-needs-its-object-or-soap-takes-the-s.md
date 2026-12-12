---
id: K-0718
kind: lesson
title: A craft row needs its object, or soap takes the soap dish
status: confirmed
by: claude
created: 2026-12-12T12:11:48+00:00
concerns: core/craft_rules.py, core/assistant_turn.py
from: commit:e71acdde
---
craft_rules checked HOMEMADE soap rows on the word soap, so "how do I make a soap dish from clay?" got cold-process soap. CLAY is checked first and its rows key on the thing made (clay with soap dish, pinch pot, burl). When adding craft rows, probe questions that name one craft inside another (a soap dish, a candle holder, an ink pot) and put the object-specific row first.
