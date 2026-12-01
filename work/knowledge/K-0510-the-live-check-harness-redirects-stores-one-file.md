---
id: K-0510
kind: lesson
title: The live-check harness redirects stores one file at a time: a missed one writes to his real data, so
status: confirmed
by: claude
created: 2026-12-01T17:47:01+00:00
concerns: tests/live_model_check.py, core/budget_manager.py
from: commit:58993a41
---
On 2026-12-01 a twentieth-sweep probe through tests/live_model_check said "I want to save $5000 by summer" and a real savings goal was saved in data/savings_goals.json: the harness pointed every budget file at its temp folder except _SAVINGS_GOALS_FILE (added after the harness was written). A fresh reviewer found it; the file held only that test goal and was removed, and the harness now redirects it. Because SEED_DIR and DATA_DIR are the same folder on his PC, a blanket redirect of every path under data/ would break the seed files (the food table, skill definitions), so instead the harness notes every file under the real data folder at import and, at exit, prints "THIS RUN WROTE TO HIS REAL DATA" with each file it created or changed (his running app own activity and communication logs listed apart). When a store gains a file, add its redirect to the harness; when a probe prints that line, stop and clean up before anything else.
