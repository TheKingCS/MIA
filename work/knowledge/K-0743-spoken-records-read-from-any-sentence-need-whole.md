---
id: K-0743
kind: lesson
title: Spoken records read from any sentence need whole words and no questions
status: confirmed
by: claude
created: 2026-12-12T21:05:14+00:00
concerns: core/maker_said.py, core/maker_spoken.py
from: commit:72b921b2
---
core/maker_said reads every sentence with core/maker_spoken readers. The brand reader matched "i sound" in "how do I soundproof my workshop?" and put up a card to set the brand voice. Fix: brand parts match whole words, and a question (_ASKING) never goes to a spoken record. Check new readers against all sweep questions with route_for.
