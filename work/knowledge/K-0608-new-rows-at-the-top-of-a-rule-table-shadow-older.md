---
id: K-0608
kind: lesson
title: New rows at the top of a rule table shadow older, narrower rows
status: confirmed
by: claude
created: 2026-12-10T16:18:48+00:00
concerns: core/truck_facts.py
from: commit:f5a0479e
---
In the vehicle sweep the tire-pressure row, put first in core/truck_facts.RULES, took "what pressure should my trailer tires be at" (the trailer row's) and "what tire pressure when pulling a trailer" (left to the model by an older review). Older sweep tests caught it. Put a general new row after narrower ones, or exclude their words, and run every tests/test_*sweep*.py file, not only the new one.
