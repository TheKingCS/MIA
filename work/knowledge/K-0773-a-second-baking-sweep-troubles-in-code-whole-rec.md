---
id: K-0773
kind: lesson
title: A second baking sweep: troubles in code, whole recipes left to the model
status: confirmed
by: claude
created: 2026-12-13T07:07:17+00:00
concerns: core/kitchen_making.py, core/assistant_turn.py
from: commit:c9e332dc
---
Baking sent 31 of 40 questions to the model. The first baking sweep decided a whole recipe stays the model (kitchen_making RULES comment), so only the 18 troubles and techniques went into BAKING; a test keeps the 13 recipe questions out of code. The flat-cookies row first took why are my cookies spreading, the first sweep answer: it now needs flat.
