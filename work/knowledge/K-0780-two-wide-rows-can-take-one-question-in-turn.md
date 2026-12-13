---
id: K-0780
kind: lesson
title: Two wide rows can take one question in turn
status: confirmed
by: claude
created: 2026-12-13T09:51:10+00:00
concerns: core/body_sums.py
from: commit:fddf5157
---
In core/body_sums.py, "how much water should I drink when exercising?" first got the daily water row (any water and drink); once that row skipped exercise words, the CDC guidance row (any how much with exercise) took it. Both needed look-aheads before the new EXERCISE row could answer. After narrowing one row, probe the question again: the next wide row may be waiting.
