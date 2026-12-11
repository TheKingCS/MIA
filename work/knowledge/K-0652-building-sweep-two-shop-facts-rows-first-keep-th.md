---
id: K-0652
kind: lesson
title: Building sweep two: shop_facts rows first; keep the anchor text
status: confirmed
by: claude
created: 2026-12-11T10:17:13+00:00
concerns: core/shop_facts.py, core/assistant_turn.py
from: commit:790b5268
---
Fifteen rows went at the top of shop_facts.RULES with one strict shop_rule route. What went wrong: the edit used the first old row's opening as its anchor and replaced it with the new rows without putting that opening back, which left RULES unclosed; restoring it fixed it. When the anchor is part of an existing row, end the replacement with the anchor itself. The new gate row excludes sagging so the older sag row keeps its question.
