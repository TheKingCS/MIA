---
id: K-0688
kind: lesson
title: Butchering sweep: a meat table checked before the kitchen rules
status: confirmed
by: claude
created: 2026-12-12T01:36:01+00:00
concerns: core/kitchen_making.py, core/assistant_turn.py
from: commit:504e4c41
---
core/kitchen_making.py MEAT is checked before RULES so the narrower butchering rows answer first; the older bacon, ham-smoking, chicken, deer, sausage and aging rows keep their questions. The curing salt dose matches the bacon row (curing salt #1, 1 level teaspoon per 5 lb). The route must not take "preserve meat without a fridge": that is the survival sweep answer (offgrid_rule); only cure and salt-cure go to MEAT.
