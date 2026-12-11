---
id: K-0677
kind: lesson
title: A broad first row can take an older narrower question
status: confirmed
by: claude
created: 2026-12-11T21:49:53+00:00
concerns: core/equipment_rules.py
from: commit:4d822213
---
Equipment sweep two added a three-point hitch explainer as a first row; it took "how much weight can a 3 point hitch lift" from the older capacity row (test_eighty_third_sweep caught it). Fix: a lookahead on the new row excluding weight, lift capacity and category words. When a new first row names a whole topic, gate it off the specific questions older rows already answer.
