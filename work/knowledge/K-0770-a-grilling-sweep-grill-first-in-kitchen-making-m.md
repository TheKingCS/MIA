---
id: K-0770
kind: lesson
title: A grilling sweep: GRILL first in kitchen_making; medium rare is not raw
status: confirmed
by: claude
created: 2026-12-13T05:49:05+00:00
concerns: core/kitchen_making.py, core/kitchen_sums.py, core/assistant_turn.py
from: commit:8f4f238a
---
Grilling sent 34 of 40 questions to the model, and what temperature is medium rare steak got the raw-meat warning because safe_temp _RAW matched the word rare. _DONENESS now answers rare to well done first (rare chicken and tartare still get the raw answer). GRILL in kitchen_making is checked first; three rows first took compost flipping, a truck grill and a leather rub, so flipping needs a food word, a grill clean excludes vehicles, and a rub needs dry rub or a meat word.
