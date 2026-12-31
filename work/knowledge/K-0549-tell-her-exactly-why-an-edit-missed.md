---
id: K-0549
kind: lesson
title: Tell her exactly why an edit missed
status: confirmed
by: claude
created: 2026-12-31T00:32:00+00:00
concerns: core/mia_coder.py, core/coder_bench.py
from: dec:DEC-0308
---
Her coder's edits to whole functions kept missing and she was told only 'its passage is missing'. She took the edit as made and quoted her own version next, so one slip failed the lesson. Live runs showed she drops blank lines from long passages. locate() now matches with blank lines aside, and why_not_found() names the first line that doesn't fit and says the file is unchanged. The same exercise went from failing to 5 of 5. Watch what the model really sends before blaming the model.
