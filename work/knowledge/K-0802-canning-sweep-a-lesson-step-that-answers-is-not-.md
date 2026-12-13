---
id: K-0802
kind: lesson
title: Canning sweep: a lesson step that answers is not always the answer
status: confirmed
by: claude
created: 2026-12-13T17:04:16+00:00
concerns: core/kitchen_making.py, core/lesson_answer.py
from: commit:5398f0ae
---
The preserving lessons answered "can I can soup?" and "how do I can chicken?" with the canner-venting step, which counted as answered in code. Read each code answer in a sweep, not only the model misses. The lessons stand aside through NOT_ASKS / _CANNING_OWN; canning times stay the USDA tested tables (core/canning_times).
