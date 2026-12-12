---
id: K-0684
kind: lesson
title: A shared safety sentence needs a capital and a lowercase form
status: confirmed
by: claude
created: 2026-12-12T00:05:49+00:00
concerns: core/house_fixes.py
from: commit:f14e9fe1
---
Electrical sweep: house_fixes ELECTRIC repeats the breaker-off rule in each repair through DEAD (a sentence) and _DEAD (after a colon). A string-replace script that missed its target replaced a row with the bare name X, breaking the outlet-testing answer until caught by reading the joined text; read each changed answer whole after a scripted edit.
